"""Findet PROPAN-O-MAT-Waagen in Home Assistant.

Automatisch ist eine Waage jedes Gerät mit einem Sensor „Waage Rohwert“ (ESPHome-Firmware gasflaschenwaage.yaml). Im Panel
unter Einstellungen lassen sich die Waagen auch von Hand wählen (Liste von Geräte-IDs, siehe kandidaten()). Die übrigen
Entitäten werden über ihren Namen aus der Firmware zugeordnet. Entitäten ohne Gerät (z. B. Vorlagen zum Testen) werden über
den Präfix der Entitäts-ID gruppiert: sensor.<präfix>_waage_rohwert, sensor.<präfix>_gas_restmenge, …
"""

from __future__ import annotations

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


def _rolle_von(domain: str, name: str | None, object_id: str, alt: bool = True) -> str | None:
    for rolle, dom, fw_name in _namen(alt):
        if dom == domain and name and name.strip().lower() == fw_name.lower():
            return rolle
    for rolle, dom, fw_name in sorted(_namen(alt), key=lambda r: -len(slugify(r[2]))):
        if dom == domain and (object_id == slugify(fw_name) or object_id.endswith("_" + slugify(fw_name))):
            return rolle
    return None


def _auto_geraete(hass: HomeAssistant) -> set[str]:
    """device_ids aller Geräte mit „Waage Rohwert“"""
    return {e.device_id for e in list(er.async_get(hass).entities.values())
            if e.device_id and e.domain == "sensor"
            and _rolle_von("sensor", e.original_name or e.name, e.entity_id.split(".", 1)[1]) == "roh"}


def _geraetename(dev) -> str:
    return (dev.name_by_user or dev.name or "PROPAN-O-MAT") if dev else "PROPAN-O-MAT"


def kandidaten(hass: HomeAssistant) -> list[dict]:
    """Geräte, die im Panel als Waage gewählt werden können: alle ESPHome-Geräte und alle mit „Waage Rohwert“."""
    dev_reg = dr.async_get(hass)
    auto = _auto_geraete(hass)
    esphome = {e.entry_id for e in hass.config_entries.async_entries("esphome")}
    liste = []
    for dev in list(dev_reg.devices.values()):
        if dev.id in auto or (dev.config_entries & esphome):
            liste.append({"id": dev.id, "name": _geraetename(dev), "auto": dev.id in auto,
                          "modell": " ".join(x for x in (dev.manufacturer, dev.model) if x) or None})
    for w in _praefix_waagen(hass, set()):
        liste.append({"id": w.schluessel, "name": w.name, "auto": True, "modell": "Entitäten ohne Gerät"})
    return sorted(liste, key=lambda k: (not k["auto"], k["name"].lower()))


def finde_waagen(hass: HomeAssistant, auswahl: list[str] | None = None) -> list[Waage]:
    """Waagen suchen; auswahl = von Hand gewählte Geräte (device_id oder „praefix:…“), None = automatisch"""
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    waagen: dict[str, Waage] = {}

    # 1. Geräte: automatisch die mit „Waage Rohwert“, sonst die gewählten
    ids = _auto_geraete(hass) if auswahl is None else [x for x in auswahl if not x.startswith("praefix:")]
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
    for w in _praefix_waagen(hass, belegt):
        if auswahl is None or w.schluessel in auswahl:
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
