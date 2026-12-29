"""PROPAN-O-MAT: Protokoll, Auswertung und Seitenpanel für die Gasflaschenwaage.

- schreibt für jede gefundene Waage jeden Messwert (Rohwert, Gewicht, Akku, WLAN, optional Temperatur) in eine CSV-Datei
  unter <config>/propan_o_mat/
- wertet das Protokoll aus (Rauschen, Einschwingen nach dem Aufwachen, Tagesgang, Temperatur, Kalibrierung) und gibt
  Empfehlungen, wie die Wägung besser wird
- Seitenpanel „PROPAN-O-MAT“ mit Geräteauswahl
"""

from __future__ import annotations

import asyncio
import logging
import os
import time
from bisect import bisect_right
from functools import partial
from collections import deque
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import CoreState, Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util
from homeassistant.util import slugify

from . import protokoll
from .analyse import auswerten
from .const import CONF_AUFBEWAHRUNG, DOMAIN, KORREKTUREN, PROTOKOLL_WERTE, STANDARD_AUFBEWAHRUNG
from .geraete import Waage, erstauswahl, finde_waagen

_LOGGER = logging.getLogger(__name__)

PLATTFORMEN: list[str] = []


def _zahl(state):
    if state is None or state.state in ("unknown", "unavailable", "", None):
        return None
    try:
        return float(state.state)
    except (TypeError, ValueError):
        return None


class Verwaltung:
    """Hält die gefundenen Waagen, schreibt das Protokoll und liefert die Auswertung."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.ordner = hass.config.path(DOMAIN)
        self.store: Store = Store(hass, 1, f"{DOMAIN}.einstellungen")
        self.einstellungen: dict = {"geraete": {}}
        self.waagen: dict[str, Waage] = {}
        self._abmelden: list = []
        self._ausstehend: dict[str, object] = {}
        self._sperren: dict[str, asyncio.Lock] = {}
        self._cache: dict[str, tuple] = {}             # letzte Auswertung je Waage
        self._start_ab = None
        self._tracker: list = []
        self.letzte_roh: dict[str, deque] = {}          # für „Referenz erfassen“: (ts, roh) der letzten Werte

    # -------------------------------------------------------------- Start/Stop
    async def async_start(self) -> None:
        self.einstellungen = await self.store.async_load() or {"geraete": {}}
        self.einstellungen.setdefault("geraete", {})
        if not isinstance(self.einstellungen.get("auswahl"), list):
            # Erster Start (oder Stand vor der Auswahl im Panel): einmalig die Waagen übernehmen, die bisher automatisch gefunden
            # wurden. Danach gilt nur noch die Auswahl im Panel – keine automatische Suche mehr.
            self._erstauswahl_offen = True
        self.aktualisieren()
        self._abmelden.append(self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._registry_geaendert))
        if self.hass.state is not CoreState.running:   # Vorlagen-/ESPHome-Entitäten sind erst nach dem Start alle da
            self._start_ab = self.hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, self._gestartet)
        tage = self.entry.options.get(CONF_AUFBEWAHRUNG, STANDARD_AUFBEWAHRUNG)
        for schluessel in list(self.einstellungen["geraete"]):
            await self.hass.async_add_executor_job(protokoll.kuerzen, self.pfad(schluessel), tage)

    async def async_stop(self) -> None:
        for ab in self._abmelden:
            ab()
        self._abmelden.clear()
        if self._start_ab:
            self._start_ab()
            self._start_ab = None
        self._tracker_ab()

    @callback
    def _gestartet(self, _event: Event) -> None:
        self._start_ab = None
        self.aktualisieren()

    def _erstauswahl(self) -> None:
        """beim ersten Aufruf nach dem Start von HA (Entitäten sind dann alle angemeldet)"""
        if getattr(self, "_erstauswahl_offen", False) and self.hass.state is CoreState.running:
            self._erstauswahl_offen = False
            self.einstellungen["auswahl"] = erstauswahl(self.hass)
            self.store.async_delay_save(lambda: self.einstellungen, 1)
            _LOGGER.info("PROPAN-O-MAT: Waagen übernommen: %s", self.einstellungen["auswahl"])

    @callback
    def _registry_geaendert(self, _event: Event) -> None:
        async_call_later(self.hass, 2, self._spaeter_aktualisieren)

    @callback
    def _spaeter_aktualisieren(self, _now) -> None:
        self.aktualisieren()

    def _tracker_ab(self) -> None:
        for ab in getattr(self, "_tracker", []):
            ab()
        self._tracker = []

    @callback
    def aktualisieren(self, erzwingen: bool = False) -> None:
        """Waagen neu suchen und Protokoll-Tracker neu setzen"""
        self._erstauswahl()
        neu = {w.schluessel: w for w in finde_waagen(self.hass, self.einstellungen.get("auswahl") or [])}
        if not erzwingen and getattr(self, "_tracker", None) and \
                {k: (w.name, w.entitaeten) for k, w in neu.items()} == {k: (w.name, w.entitaeten) for k, w in self.waagen.items()}:
            return
        self.waagen = neu
        self._tracker_ab()
        for w in neu.values():
            g = self.einstellungen["geraete"].setdefault(w.schluessel, {})
            if "datei" not in g:                          # Dateiname bleibt, auch wenn das Gerät umbenannt wird
                basis = slugify(w.name) or "waage"
                namen = {x.get("datei") for x in self.einstellungen["geraete"].values()}
                datei, i = f"{basis}.csv", 2
                while datei in namen:
                    datei, i = f"{basis}_{i}.csv", i + 1
                g["datei"] = datei
                self.store.async_delay_save(lambda: self.einstellungen, 1)
            beobachten = [w.entitaeten[r] for r in ("roh", "online", "temp_in") if r in w.entitaeten]
            if beobachten:
                self._tracker.append(async_track_state_change_event(
                    self.hass, beobachten, partial(self._zustand, w.schluessel)))
            if g.get("temp_entity") and "temp_in" in w.entitaeten:      # Temperatur laufend nachführen, solange die Waage wach ist
                self._tracker.append(async_track_state_change_event(
                    self.hass, [g["temp_entity"]], partial(self._temp_geaendert, w.schluessel)))
        _LOGGER.debug("PROPAN-O-MAT: %d Waage(n): %s", len(neu), ", ".join(w.name for w in neu.values()))

    def pfad(self, schluessel: str) -> str:
        g = self.einstellungen["geraete"].get(schluessel, {})
        return os.path.join(self.ordner, g.get("datei", "waage.csv"))

    # -------------------------------------------------------------- Protokoll
    @callback
    def _zustand(self, schluessel: str, event: Event) -> None:
        w = self.waagen.get(schluessel)
        neu, alt = event.data.get("new_state"), event.data.get("old_state")
        if not w or neu is None:
            return
        eid = event.data["entity_id"]
        if eid == w.entitaeten.get("temp_in"):
            # Einstellung der Waage wird verfügbar = Waage ist aufgewacht: gleich die Temperatur hineinschreiben
            if neu.state != "unavailable" and (alt is None or alt.state == "unavailable"):
                self.temp_schreiben(schluessel)
            return
        if eid == w.entitaeten.get("online"):
            if neu.state in ("on", "off") and (alt is None or alt.state != neu.state):
                self._schreiben(schluessel, {"ts": neu.last_changed.timestamp(), "typ": "wach" if neu.state == "on" else "schlaf"})
                if neu.state == "on" and self.einstellungen["geraete"].get(schluessel, {}).get("ausstehend"):
                    # Waage ist aufgewacht: ausstehende Korrekturen jetzt schreiben (Entitäten brauchen einen Moment)
                    async_call_later(self.hass, 3, partial(self._korrektur_spaeter, schluessel))
            return
        roh = _zahl(neu)
        if roh is None:
            return
        ts = neu.last_updated.timestamp()
        self.letzte_roh.setdefault(schluessel, deque(maxlen=200)).append((ts, roh))
        if schluessel in self._ausstehend:
            return
        # Gewicht & Co. kommen von der Firmware Millisekunden nach dem Rohwert – kurz warten, dann eine Zeile schreiben

        @callback
        def _spaeter(_now, ts=ts, roh=roh):
            self._ausstehend.pop(schluessel, None)
            zeile = {"ts": ts, "typ": "messung", "roh": roh}
            for spalte, rolle in PROTOKOLL_WERTE.items():
                if spalte != "roh" and rolle in w.entitaeten:
                    zeile[spalte] = _zahl(self.hass.states.get(w.entitaeten[rolle]))
            temp = self.einstellungen["geraete"].get(schluessel, {}).get("temp_entity") or w.entitaeten.get("temp_fw")
            if temp:
                zeile["temp"] = _zahl(self.hass.states.get(temp))
            self._schreiben(schluessel, zeile)

        self._ausstehend[schluessel] = async_call_later(self.hass, 0.5, _spaeter)

    @callback
    def _schreiben(self, schluessel: str, zeile: dict) -> None:
        zeile.setdefault("zeit", dt_util.as_local(dt_util.utc_from_timestamp(zeile["ts"])).isoformat(timespec="seconds"))
        self.hass.async_create_task(self._schreiben_async(schluessel, [zeile]))

    async def _schreiben_async(self, schluessel: str, zeilen: list[dict]) -> None:
        sperre = self._sperren.setdefault(schluessel, asyncio.Lock())
        async with sperre:
            await self.hass.async_add_executor_job(protokoll.schreibe_zeilen, self.pfad(schluessel), zeilen)

    async def async_ereignis(self, schluessel: str, zeile: dict) -> None:
        zeile.setdefault("ts", dt_util.utcnow().timestamp())
        zeile.setdefault("zeit", dt_util.as_local(dt_util.utc_from_timestamp(zeile["ts"])).isoformat(timespec="seconds"))
        await self._schreiben_async(schluessel, [zeile])

    async def async_lesen(self, schluessel: str, tage: float | None):
        seit = dt_util.utcnow().timestamp() - tage * 86400 if tage else None
        sperre = self._sperren.setdefault(schluessel, asyncio.Lock())
        async with sperre:
            return await self.hass.async_add_executor_job(protokoll.lese_csv, self.pfad(schluessel), seit)

    async def async_auswerten(self, schluessel: str, tage: float, **kw) -> dict:
        """Auswertung mit Zwischenspeicher: unverändertes Protokoll (Größe, Zeitstempel) und gleiche Parameter → letztes Ergebnis.
        Höchstens 5 min alt, weil der Zeitraum mitwandert."""
        pfad = self.pfad(schluessel)
        schluessel_cache = (schluessel, tage, tuple(sorted(kw.items())))
        alt = self._cache.get(schluessel)

        def _rechnen():
            start = time.monotonic()
            try:
                st = os.stat(pfad)
                stand = (st.st_mtime_ns, st.st_size)
            except OSError:
                stand = None
            if alt and alt[0] == schluessel_cache and alt[1] == stand and time.time() - alt[2] < 300:
                return alt, True, time.monotonic() - start
            zeilen = protokoll.lese_csv(pfad, time.time() - tage * 86400 if tage else None)
            t_lesen = time.monotonic() - start
            erg = auswerten(zeilen, **kw)
            erg["dauer_lesen_s"] = round(t_lesen, 2)
            return (schluessel_cache, stand, time.time(), erg), False, time.monotonic() - start

        sperre = self._sperren.setdefault(schluessel, asyncio.Lock())
        async with sperre:
            eintrag, aus_cache, dauer = await self.hass.async_add_executor_job(_rechnen)
        self._cache[schluessel] = eintrag
        erg = dict(eintrag[3])
        erg["aus_cache"] = aus_cache
        erg["dauer_s"] = round(dauer, 2)
        if not aus_cache:
            _LOGGER.debug("PROPAN-O-MAT: Auswertung %s (%g Tage) in %.2f s", schluessel, tage, dauer)
        return erg

    # -------------------------------------------------------------- Korrekturen in die Waage schreiben
    async def async_korrektur(self, schluessel: str, werte: dict[str, float], notiz: str | None = None) -> dict:
        """Werte (Rolle -> Zahl) vormerken und sofort schreiben, falls die Waage wach ist – sonst beim nächsten Aufwachen."""
        g = self.einstellungen["geraete"].setdefault(schluessel, {})
        g.setdefault("ausstehend", {}).update({r: float(x) for r, x in werte.items() if r in KORREKTUREN})
        await self.store.async_save(self.einstellungen)
        text = ", ".join(f"{r}={x:g}" for r, x in werte.items())
        await self.async_ereignis(schluessel, {"typ": "korrektur", "notiz": (notiz + ": " if notiz else "") + text})
        return await self.async_korrektur_anwenden(schluessel)

    # -------------------------------------------------------------- Temperatur für den Ausgleich in der Waage
    @callback
    def _temp_geaendert(self, schluessel: str, _event: Event) -> None:
        self.temp_schreiben(schluessel)

    @callback
    def temp_schreiben(self, schluessel: str) -> None:
        """Temperatur des im Panel gewählten Sensors in „Temperatur Aufstellort“ der Waage schreiben (nur wenn sie wach ist)"""
        w = self.waagen.get(schluessel)
        quelle = self.einstellungen["geraete"].get(schluessel, {}).get("temp_entity")
        ziel = w.entitaeten.get("temp_in") if w else None
        if not quelle or not ziel:
            return
        temp, st = _zahl(self.hass.states.get(quelle)), self.hass.states.get(ziel)
        if temp is None or st is None or st.state == "unavailable":
            return
        temp = round(min(80.0, max(-50.0, temp)), 1)
        jetzt = _zahl(st)
        if jetzt is not None and abs(jetzt - temp) < 0.05:
            return

        async def _schreiben() -> None:
            try:
                await self.hass.services.async_call("number", "set_value", {"entity_id": ziel, "value": temp}, blocking=True)
            except Exception as err:                      # noqa: BLE001 – Waage kann mitten im Schreiben einschlafen
                _LOGGER.debug("PROPAN-O-MAT: Temperatur nicht geschrieben: %s", err)

        self.hass.async_create_task(_schreiben())

    @callback
    def _korrektur_spaeter(self, schluessel: str, _now) -> None:
        self.hass.async_create_task(self.async_korrektur_anwenden(schluessel))

    async def async_korrektur_anwenden(self, schluessel: str) -> dict:
        g = self.einstellungen["geraete"].get(schluessel, {})
        offen = g.get("ausstehend") or {}
        w = self.waagen.get(schluessel)
        geschrieben, fehlt = [], []
        if w:
            # Nullpunkt vor Faktor, Bezugstemperatur vor Koeffizient – die Firmware rechnet nach jedem Wert neu
            for rolle in [r for r in KORREKTUREN if r in offen]:
                eid = w.entitaeten.get(rolle)
                if not eid:
                    fehlt.append(rolle)
                    continue
                st = self.hass.states.get(eid)
                if st is None or st.state in ("unavailable", "unknown"):
                    continue                              # Waage schläft – beim nächsten Aufwachen
                try:
                    await self.hass.services.async_call("number", "set_value", {"entity_id": eid, "value": offen[rolle]},
                                                        blocking=True)
                except Exception as err:                  # noqa: BLE001 – Waage kann mitten im Schreiben einschlafen
                    _LOGGER.warning("PROPAN-O-MAT: %s nicht geschrieben: %s", eid, err)
                    continue
                geschrieben.append(rolle)
        for rolle in geschrieben + fehlt:
            offen.pop(rolle, None)
        if geschrieben or fehlt:
            await self.store.async_save(self.einstellungen)
        if geschrieben:
            _LOGGER.info("PROPAN-O-MAT: Korrekturen geschrieben: %s", ", ".join(geschrieben))
        return {"geschrieben": geschrieben, "fehlt": fehlt, "ausstehend": dict(offen)}

    # -------------------------------------------------------------- Import aus dem Recorder
    async def async_import(self, schluessel: str, tage: float) -> int:
        from homeassistant.components.recorder import get_instance, history

        w = self.waagen[schluessel]
        if "roh" not in w.entitaeten:
            return 0
        ende = dt_util.utcnow()
        start = ende - timedelta(days=tage)
        ids = {r: w.entitaeten[r] for r in ("roh", "brutto", "rest", "akku_v", "wlan", "t_wach", "korrektur", "online")
               if r in w.entitaeten}
        temp = self.einstellungen["geraete"].get(schluessel, {}).get("temp_entity") or w.entitaeten.get("temp_fw")
        if temp:
            ids["temp"] = temp
        daten = await get_instance(self.hass).async_add_executor_job(
            lambda: history.get_significant_states(self.hass, start, ende, list(ids.values()),
                                                   significant_changes_only=False, no_attributes=True))

        def reihe(eid):
            out = []
            for st in daten.get(eid, []):
                v = _zahl(st)
                if v is not None:
                    out.append((st.last_updated.timestamp(), v))
            return out

        reihen = {r: reihe(eid) for r, eid in ids.items() if r not in ("roh", "online")}

        zeiten = {r: [t for t, _ in liste] for r, liste in reihen.items()}

        def wert_zu(r, ts):
            liste = reihen.get(r)
            if not liste:
                return None
            i = bisect_right(zeiten[r], ts + 1.0)      # letzter Wert bis 1 s nach dem Rohwert
            return liste[i - 1][1] if i else None

        zeilen = []
        for st in daten.get(ids["roh"], []):
            roh = _zahl(st)
            if roh is None:
                continue
            ts = st.last_updated.timestamp()
            z = {"ts": ts, "typ": "messung", "roh": roh}
            for spalte in ("brutto", "rest", "akku_v", "wlan", "temp", "t_wach"):
                z[spalte] = wert_zu(spalte, ts)
            z["korr"] = wert_zu("korrektur", ts)
            zeilen.append(z)
        letzter = None
        for st in daten.get(ids.get("online", ""), []):
            if st.state in ("on", "off") and st.state != letzter:
                zeilen.append({"ts": st.last_changed.timestamp(), "typ": "wach" if st.state == "on" else "schlaf"})
            letzter = st.state
        for z in zeilen:
            z["zeit"] = dt_util.as_local(dt_util.utc_from_timestamp(z["ts"])).isoformat(timespec="seconds")
        sperre = self._sperren.setdefault(schluessel, asyncio.Lock())
        async with sperre:
            return await self.hass.async_add_executor_job(protokoll.zusammenfuehren, self.pfad(schluessel), zeilen)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    from . import panel, websocket

    websocket.registrieren(hass)
    panel.registrieren_http(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    from . import panel

    verwaltung = Verwaltung(hass, entry)
    hass.data[DOMAIN] = verwaltung
    await verwaltung.async_start()
    await panel.async_panel_anmelden(hass)
    entry.async_on_unload(entry.add_update_listener(_optionen_geaendert))
    return True


async def _optionen_geaendert(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    from . import panel

    verwaltung: Verwaltung | None = hass.data.pop(DOMAIN, None)
    if verwaltung:
        await verwaltung.async_stop()
    panel.panel_abmelden(hass)
    return True
