"""Seitenpanel und Download des Protokolls."""

from __future__ import annotations

import os

from aiohttp import web

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import HomeAssistantView, StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import DOMAIN, PANEL_ELEMENT, PANEL_URL, STATIC_URL, VERSION

_HTTP = f"{DOMAIN}_http"


def registrieren_http(hass: HomeAssistant) -> None:
    hass.http.register_view(ProtokollView())


async def async_panel_anmelden(hass: HomeAssistant) -> None:
    if not hass.data.get(_HTTP):                       # statische Pfade lassen sich nur einmal je HA-Lauf anmelden
        await hass.http.async_register_static_paths([
            StaticPathConfig(STATIC_URL, os.path.join(os.path.dirname(__file__), "frontend"), cache_headers=False)])
        hass.data[_HTTP] = True
    if PANEL_URL in hass.data.get(frontend.DATA_PANELS, {}):
        return
    datei = os.path.join(os.path.dirname(__file__), "frontend", "propan-o-mat-panel.js")
    stand = int(await hass.async_add_executor_job(os.path.getmtime, datei))   # neuer Stand = neue URL, kein alter Cache
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL,
        webcomponent_name=PANEL_ELEMENT,
        sidebar_title="PROPAN-O-MAT",
        sidebar_icon="mdi:propane-tank",
        module_url=f"{STATIC_URL}/propan-o-mat-panel.js?v={VERSION}-{stand}",
        require_admin=False,
        config={},
    )


def panel_abmelden(hass: HomeAssistant) -> None:
    if PANEL_URL in hass.data.get(frontend.DATA_PANELS, {}):
        frontend.async_remove_panel(hass, PANEL_URL)


class ProtokollView(HomeAssistantView):
    """GET /api/propan_o_mat/protokoll/<geraet> – Protokoll als CSV"""

    url = f"/api/{DOMAIN}/protokoll/{{geraet}}"
    name = f"api:{DOMAIN}:protokoll"
    requires_auth = True

    async def get(self, request: web.Request, geraet: str) -> web.StreamResponse:
        hass: HomeAssistant = request.app["hass"]
        v = hass.data.get(DOMAIN)
        if v is None or geraet not in v.einstellungen["geraete"]:
            return web.Response(status=404, text="Waage nicht gefunden")
        pfad = v.pfad(geraet)
        if not await hass.async_add_executor_job(os.path.exists, pfad):
            return web.Response(status=404, text="Noch kein Protokoll")
        return web.FileResponse(pfad, headers={
            "Content-Type": "text/csv; charset=utf-8",
            "Content-Disposition": f'attachment; filename="{os.path.basename(pfad)}"',
        })
