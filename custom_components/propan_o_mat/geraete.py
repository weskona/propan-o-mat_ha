"""Findet PROPAN-O-MAT-Waagen in Home Assistant.

Welche Geräte Waagen sind, wählt man im Panel unter Einstellungen (Liste von Geräte-IDs, Auswahl aus den ESPHome-Geräten, siehe
kandidaten()). Automatisch gesucht wird nur einmal beim ersten Start (erstauswahl), damit bestehende Waagen erhalten bleiben. Die übrigen
Entitäten werden über ihren Namen aus der Firmware zugeordnet. Entitäten ohne Gerät (z. B. Vorlagen zum Testen) werden über
den Präfix der Entitäts-ID gruppiert: sensor.<präfix>_waage_rohwert, sensor.<präfix>_gas_restmenge, …
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import slugify

from .const import ALT_NAMEN, ROLLEN


@dataclass
class Waage:
    schluessel: str                     # device_id oder "praefix:<präfix>"
    name: str
    entitaeten: dict[str, str] = field(default_factory=dict)   # Rolle -> entity_id
    device_id: str | None = None


def _namen(alt: bool = True) -> list[tuple[str, str, str]]:
    """(Rolle, Domäne, Firmware-Name), mit alt=True inkl. früherer Namen."""
    liste = [(r, dom, n) for r, (dom, n) in ROLLEN.items()]
    return liste + ([(r, dom, n) for r, (dom, n) in ALT_NAMEN.items()] if alt else [])


def _tabellen(alt: bool):
    """Einmal vorab: Namen → Rolle (Kleinschreibung) und Slugs (längste zuerst) je Domäne.
    Die Suche läuft über alle Entitäten in HA – pro Entität darf nur nachgeschlagen werden."""
    namen: dict[tuple[str, str], str] = {}
    slugs: dict[str, list[tuple[str, str]]] = {}
    for rolle, dom, fw_name in _namen(alt):
        namen.setdefault((dom, fw_name.lower()), rolle)
        slugs.setdefault(dom, []).append((slugify(fw_name), rolle))
    for liste in slugs.values():
        liste.sort(key=lambda x: -len(x[0]))
    return namen, slugs


_TABELLEN = {alt: _tabellen(alt) for alt in (False, True)}
_ROH_NAME = ROLLEN["roh"][1].lower()
_ROH_SLUG = slugify(ROLLEN["roh"][1])


def _rolle_von(domain: str, name: str | None, object_id: str, alt: bool = True) -> str | None:
    namen, slugs = _TABELLEN[alt]
    if name:
        rolle = namen.get((domain, name.strip().lower()))
        if rolle:
            return rolle
    for slug, rolle in slugs.get(domain, ()):
        if object_id == slug or object_id.endswith("_" + slug):
            return rolle
    return None


def _ist_roh(e) -> bool:
    """Schneller Vortest für die automatische Suche: ist die Entität ein „Waage Rohwert“?"""
    name = e.original_name or e.name
    oid = e.entity_id.split(".", 1)[1]
    return (bool(name) and name.strip().lower() == _ROH_NAME) or oid == _ROH_SLUG or oid.endswith("_" + _ROH_SLUG)


def _auto_geraete(hass: HomeAssistant) -> set[str]:
    """device_ids aller Geräte mit „Waage Rohwert“ (nur für erstauswahl)"""
    return {e.device_id for e in list(er.async_get(hass).entities.values())
            if e.device_id and e.domain == "sensor" and _ist_roh(e)}


def _geraetename(dev) -> str:
    return (dev.name_by_user or dev.name or "PROPAN-O-MAT") if dev else "PROPAN-O-MAT"


def erstauswahl(hass: HomeAssistant) -> list[str]:
    """Einmalig beim ersten Start: bisher automatisch gefundene Waagen als Auswahl übernehmen"""
    return sorted(_auto_geraete(hass)) + [w.schluessel for w in _praefix_waagen(hass, set())]


def kandidaten(hass: HomeAssistant, auswahl: list[str] | None = None, zeiten: dict | None = None) -> list[dict]:
    """Geräte für die Auswahl im Panel: alle ESPHome-Geräte (dazu gewählte, auch wenn sie nicht von ESPHome sind).
    „rohwert“ = Gerät hat den Sensor „Waage Rohwert“, ist also sehr wahrscheinlich eine PROPAN-O-MAT.
    Nur über die Indizes von HA (Geräte je Integrationseintrag, Zustände je Domäne) – kein Durchlauf über alle Geräte
    oder Entitäten, das war auf manchen Systemen sekundenlang."""
    zeiten = {} if zeiten is None else zeiten
    t = time.monotonic()
    dev_reg = dr.async_get(hass)
    ent_reg = er.async_get(hass)
    geraete = {}
    for entry in hass.config_entries.async_entries("esphome"):
        for dev in dr.async_entries_for_config_entry(dev_reg, entry.entry_id):
            geraete[dev.id] = dev
    for device_id in auswahl or []:
        if not device_id.startswith("praefix:") and device_id not in geraete:
            dev = dev_reg.async_get(device_id)
            if dev:
                geraete[device_id] = dev
    zeiten["start"] = round(time.monotonic() - t, 3)

    t = time.monotonic()
    mit_rohwert = set()
    for st in hass.states.async_all("sensor"):
        oid = st.entity_id.split(".", 1)[1]
        if oid == _ROH_SLUG or oid.endswith("_" + _ROH_SLUG):
            reg = ent_reg.async_get(st.entity_id)
            if reg and reg.device_id:
                mit_rohwert.add(reg.device_id)
    liste = [{"id": dev.id, "name": _geraetename(dev), "rohwert": dev.id in mit_rohwert,
              "modell": " ".join(x for x in (dev.manufacturer, dev.model) if x) or None} for dev in geraete.values()]
    zeiten["geraete"] = round(time.monotonic() - t, 3)
    zeiten["anzahl"] = len(liste)

    t = time.monotonic()
    for w in _praefix_waagen(hass, set()):
        liste.append({"id": w.schluessel, "name": w.name, "rohwert": True, "modell": "Entitäten ohne Gerät"})
    zeiten["ohne_geraet"] = round(time.monotonic() - t, 3)
    return sorted(liste, key=lambda k: (not k["rohwert"], k["name"].lower()))


def finde_waagen(hass: HomeAssistant, auswahl: list[str]) -> list[Waage]:
    """Die gewählten Waagen (device_id oder „praefix:…“) mit ihren Entitäten"""
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    waagen: dict[str, Waage] = {}

    # 1. Geräte
    ids = [x for x in auswahl if not x.startswith("praefix:")]
    for device_id in ids:
        dev = dev_reg.async_get(device_id)
        if dev is None:
            continue
        waagen[device_id] = Waage(schluessel=device_id, name=_geraetename(dev), device_id=device_id)
    for w in waagen.values():
        eintraege = [e for e in er.async_entries_for_device(ent_reg, w.device_id) if not e.disabled_by]
        for alt in (False, True):              # erst aktuelle Namen, dann frühere (ältere Firmware)
            for e in eintraege:
                rolle = _rolle_von(e.domain, e.original_name or e.name, e.entity_id.split(".", 1)[1], alt)
                if rolle and rolle not in w.entitaeten:
                    w.entitaeten[rolle] = e.entity_id

    # 2. Entitäten ohne Gerät: über den Präfix der Entitäts-ID
    belegt = {eid for w in waagen.values() for eid in w.entitaeten.values()}
    praefixe = {x for x in auswahl if x.startswith("praefix:")}
    if praefixe:
        for w in _praefix_waagen(hass, belegt):
            if w.schluessel in praefixe:
                waagen[w.schluessel] = w
    return sorted(waagen.values(), key=lambda w: w.name.lower())


def _praefix_waagen(hass: HomeAssistant, belegt: set[str]) -> list[Waage]:
    ent_reg = er.async_get(hass)
    waagen = []
    roh_suffix = "_" + slugify(ROLLEN["roh"][1])
    for st in hass.states.async_all("sensor"):
        oid = st.entity_id.split(".", 1)[1]
        if st.entity_id in belegt or not oid.endswith(roh_suffix):
            continue
        reg = ent_reg.async_get(st.entity_id)
        if reg and reg.device_id:
            continue
        praefix = oid[: -len(roh_suffix)]
        w = Waage(schluessel=f"praefix:{praefix}", name=st.attributes.get("friendly_name", praefix).replace(" Waage Rohwert", ""))
        for rolle, dom, fw_name in _namen():
            eid = f"{dom}.{praefix}_{slugify(fw_name)}"
            if rolle not in w.entitaeten and hass.states.get(eid) is not None:
                w.entitaeten[rolle] = eid
        waagen.append(w)
    return waagen
