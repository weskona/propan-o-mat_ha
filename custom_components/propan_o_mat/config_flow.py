"""Einrichtung über Einstellungen → Geräte & Dienste → Integration hinzufügen → PROPAN-O-MAT."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback

from .const import CONF_AUFBEWAHRUNG, DOMAIN, STANDARD_AUFBEWAHRUNG


class PropanOMatConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="PROPAN-O-MAT", data={},
                                           options={CONF_AUFBEWAHRUNG: user_input[CONF_AUFBEWAHRUNG]})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_AUFBEWAHRUNG, default=STANDARD_AUFBEWAHRUNG): vol.All(vol.Coerce(int), vol.Range(min=7, max=3650)),
        }))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return PropanOMatOptionsFlow()


class PropanOMatOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input=None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        aktuell = self.config_entry.options.get(CONF_AUFBEWAHRUNG, STANDARD_AUFBEWAHRUNG)
        return self.async_show_form(step_id="init", data_schema=vol.Schema({
            vol.Required(CONF_AUFBEWAHRUNG, default=aktuell): vol.All(vol.Coerce(int), vol.Range(min=7, max=3650)),
        }))
