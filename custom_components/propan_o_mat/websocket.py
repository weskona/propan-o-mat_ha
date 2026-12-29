"""WebSocket-Befehle für das Seitenpanel."""

from __future__ import annotations

import statistics
import time
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

from .const import DOMAIN, KORREKTUREN, VERSION, WACH_ENTITY
from .geraete import kandidaten


def registrieren(hass: HomeAssistant) -> None:
    for befehl in (ws_geraete, ws_auswertung, ws_ereignis, ws_referenz, ws_einstellungen, ws_import, ws_korrektur,
                   ws_kandidaten, ws_auswahl):
        websocket_api.async_register_command(hass, befehl)


def _verwaltung(hass, connection, msg):
    v = hass.data.get(DOMAIN)
    if v is None:
        connection.send_error(msg["id"], "nicht_eingerichtet", "PROPAN-O-MAT ist nicht eingerichtet")
        return None
    if "geraet" in msg and msg["geraet"] not in v.waagen:
        v.aktualisieren()
        if msg["geraet"] not in v.waagen:
            connection.send_error(msg["id"], "unbekannt", "Waage nicht gefunden")
            return None
    return v


def _zahl(hass, eid):
    st = hass.states.get(eid) if eid else None
    try:
        return float(st.state) if st else None
    except (TypeError, ValueError):
        return None


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/geraete"})
@callback
def ws_geraete(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    start = time.monotonic()
    v = _verwaltung(hass, connection, msg)
    if v is None:
        return
    v.aktualisieren()
    connection.send_result(msg["id"], {
        "dauer_s": round(time.monotonic() - start, 3),
        "version": VERSION,
        "wach_entity": WACH_ENTITY if hass.states.get(WACH_ENTITY) else None,
        "auswahl": v.einstellungen.get("auswahl"),
        "geraete": [{
            "id": w.schluessel,
            "name": w.name,
            "device_id": w.device_id,
            "entitaeten": w.entitaeten,
            "datei": v.einstellungen["geraete"].get(w.schluessel, {}).get("datei"),
            "temp_entity": v.einstellungen["geraete"].get(w.schluessel, {}).get("temp_entity"),
            "ausstehend": v.einstellungen["geraete"].get(w.schluessel, {}).get("ausstehend") or {},
        } for w in v.waagen.values()],
    })


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/auswertung",
    vol.Required("geraet"): str,
    vol.Optional("tage", default=7): vol.All(vol.Coerce(float), vol.Range(min=0.04, max=3650)),
})
@websocket_api.async_response
async def ws_auswertung(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    v = _verwaltung(hass, connection, msg)
    if v is None:
        return
    w = v.waagen[msg["geraet"]]
    offset = _zahl(hass, w.entitaeten.get("offset"))
    faktor = _zahl(hass, w.entitaeten.get("faktor"))
    leer = _zahl(hass, w.entitaeten.get("leer"))
    utc_offset = dt_util.now().utcoffset()
    erg = await v.async_auswerten(w.schluessel, msg["tage"], offset=offset, faktor=faktor, leergewicht=leer,
                                  utc_offset_s=utc_offset.total_seconds() if utc_offset else 0)
    erg["datei"] = v.einstellungen["geraete"].get(w.schluessel, {}).get("datei")
    connection.send_result(msg["id"], erg)


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/ereignis",
    vol.Required("geraet"): str,
    vol.Required("typ"): vol.In(["notiz", "flaschenwechsel"]),
    vol.Optional("notiz", default=""): vol.All(str, vol.Length(max=500)),
})
@websocket_api.async_response
async def ws_ereignis(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    v = _verwaltung(hass, connection, msg)
    if v is None:
        return
    await v.async_ereignis(msg["geraet"], {"typ": msg["typ"], "notiz": msg["notiz"].replace("\n", " ") or None})
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/referenz",
    vol.Required("geraet"): str,
    vol.Required("gewicht"): vol.All(vol.Coerce(float), vol.Range(min=0, max=200)),
    vol.Optional("sekunden", default=30): vol.All(vol.Coerce(float), vol.Range(min=5, max=600)),
    vol.Optional("notiz", default=""): vol.All(str, vol.Length(max=500)),
})
@websocket_api.async_response
async def ws_referenz(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Referenzmessung: Median der Rohwerte der letzten x Sekunden zusammen mit dem bekannten Gewicht speichern"""
    v = _verwaltung(hass, connection, msg)
    if v is None:
        return
    jetzt = dt_util.utcnow().timestamp()
    werte = [r for t, r in v.letzte_roh.get(msg["geraet"], []) if t >= jetzt - msg["sekunden"]]
    if len(werte) < 3:
        connection.send_error(msg["id"], "zu_wenig_werte",
                              f"Nur {len(werte)} Rohwerte in den letzten {msg['sekunden']:.0f} s – Waage wach halten und warten, "
                              "bis laufend Werte kommen (alle ca. 3 s).")
        return
    roh = statistics.median(werte)
    streuung = statistics.pstdev(werte) if len(werte) > 1 else 0
    await v.async_ereignis(msg["geraet"], {"typ": "referenz", "wert": msg["gewicht"], "roh": roh, "n": len(werte),
                                           "notiz": msg["notiz"].replace("\n", " ") or None})
    connection.send_result(msg["id"], {"roh": roh, "n": len(werte), "streuung_roh": streuung})


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/einstellungen",
    vol.Required("geraet"): str,
    vol.Optional("temp_entity"): vol.Any(None, str),
})
@websocket_api.async_response
async def ws_einstellungen(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    v = _verwaltung(hass, connection, msg)
    if v is None:
        return
    g = v.einstellungen["geraete"].setdefault(msg["geraet"], {})
    if "temp_entity" in msg:
        eid = msg["temp_entity"] or None
        if eid and hass.states.get(eid) is None:
            connection.send_error(msg["id"], "unbekannt", f"{eid} gibt es nicht")
            return
        g["temp_entity"] = eid
    await v.store.async_save(v.einstellungen)
    v.aktualisieren(erzwingen=True)          # Tracker auf den neuen Sensor setzen
    v.temp_schreiben(msg["geraet"])
    connection.send_result(msg["id"], g)


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/import",
    vol.Required("geraet"): str,
    vol.Optional("tage", default=30): vol.All(vol.Coerce(float), vol.Range(min=0.04, max=365)),
})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_import(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    v = _verwaltung(hass, connection, msg)
    if v is None:
        return
    if "recorder" not in hass.config.components:
        connection.send_error(msg["id"], "kein_recorder", "Der Recorder ist nicht aktiv")
        return
    n = await v.async_import(msg["geraet"], msg["tage"])
    connection.send_result(msg["id"], {"neu": n})


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/korrektur",
    vol.Required("geraet"): str,
    vol.Required("werte"): {vol.In(KORREKTUREN): vol.Coerce(float)},
    vol.Optional("notiz", default=""): vol.All(str, vol.Length(max=200)),
})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_korrektur(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Korrekturen (Kalibrierung, Einschwingen, Temperatur) in die Waage schreiben – schläft sie, beim nächsten Aufwachen"""
    v = _verwaltung(hass, connection, msg)
    if v is None:
        return
    if not msg["werte"]:
        connection.send_error(msg["id"], "leer", "Keine Werte")
        return
    w = v.waagen[msg["geraet"]]
    fehlt = [r for r in msg["werte"] if r not in w.entitaeten]
    if fehlt:
        connection.send_error(msg["id"], "firmware_alt",
                              "Die Firmware der Waage kennt diese Einstellungen noch nicht – bitte neue Firmware aufspielen.")
        return
    erg = await v.async_korrektur(msg["geraet"], msg["werte"], msg["notiz"] or None)
    connection.send_result(msg["id"], erg)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/kandidaten"})
@callback
def ws_kandidaten(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """ESPHome-Geräte, die als Waage gewählt werden können, und die aktuelle Auswahl"""
    v = _verwaltung(hass, connection, msg)
    if v is None:
        return
    start = time.monotonic()
    auswahl = v.einstellungen.get("auswahl") or []
    zeiten: dict = {}
    liste = kandidaten(hass, auswahl, zeiten)
    connection.send_result(msg["id"], {"auswahl": auswahl, "geraete": liste, "dauer_s": round(time.monotonic() - start, 3),
                                       "zeiten": zeiten})


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/auswahl",
    vol.Required("geraete"): [str],
})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_auswahl(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    v = _verwaltung(hass, connection, msg)
    if v is None:
        return
    v.einstellungen["auswahl"] = list(dict.fromkeys(msg["geraete"]))
    await v.store.async_save(v.einstellungen)
    v.aktualisieren()
    connection.send_result(msg["id"], {"auswahl": v.einstellungen.get("auswahl"), "anzahl": len(v.waagen)})
