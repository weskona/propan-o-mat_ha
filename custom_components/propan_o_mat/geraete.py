"""Findet PROPAN-O-MAT-Waagen in Home Assistant.

Eine Waage ist jedes Gerät mit einem Sensor „Waage Rohwert“ (ESPHome-Firmware gasflaschenwaage.yaml). Die übrigen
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
    return liste + ([(r, ROLLEN[r][0], n) for r, n in ALT_NAMEN.items()] if alt else [])


def _rolle_von(domain: str, name: str | None, object_id: str, alt: bool = True) -> str | None:
    for rolle, dom, fw_name in _namen(alt):
        if dom == domain and name and name.strip().lower() == fw_name.lower():
            return rolle
    for rolle, dom, fw_name in sorted(_namen(alt), key=lambda r: -len(slugify(r[2]))):
        if dom == domain and (object_id == slugify(fw_name) or object_id.endswith("_" + slugify(fw_name))):
            return rolle
    return None


def finde_waagen(hass: HomeAssistant) -> list[Waage]:
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    waagen: dict[str, Waage] = {}

    # 1. Geräte mit „Waage Rohwert“
    for e in list(ent_reg.entities.values()):
        if not e.device_id or e.domain != "sensor":
            continue
        if _rolle_von("sensor", e.original_name or e.name, e.entity_id.split(".", 1)[1]) == "roh":
            dev = dev_reg.async_get(e.device_id)
            name = (dev.name_by_user or dev.name) if dev else e.device_id
            waagen[e.device_id] = Waage(schluessel=e.device_id, name=name or "PROPAN-O-MAT", device_id=e.device_id)
    for w in waagen.values():
        eintraege = [e for e in er.async_entries_for_device(ent_reg, w.device_id) if not e.disabled_by]
        for alt in (False, True):              # erst aktuelle Namen, dann frühere (ältere Firmware)
            for e in eintraege:
                rolle = _rolle_von(e.domain, e.original_name or e.name, e.entity_id.split(".", 1)[1], alt)
                if rolle and rolle not in w.entitaeten:
                    w.entitaeten[rolle] = e.entity_id

    # 2. Entitäten ohne Gerät: über den Präfix der Entitäts-ID
    belegt = {eid for w in waagen.values() for eid in w.entitaeten.values()}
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
        waagen[w.schluessel] = w
    return sorted(waagen.values(), key=lambda w: w.name.lower())
