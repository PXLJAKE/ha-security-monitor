"""Config flow: single instance, no options needed to get started."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import callback

from .const import CONF_MONITOR_CONNECTIONS, DEFAULT_MONITOR_CONNECTIONS, DOMAIN


def monitor_connections(entry: ConfigEntry) -> bool:
    """Whether outbound connections are scanned and traced (on unless switched off)."""
    return entry.options.get(CONF_MONITOR_CONNECTIONS, DEFAULT_MONITOR_CONNECTIONS)


class SecurityMonitorConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="Security Monitor", data={})
        return self.async_show_form(step_id="user")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> SecurityMonitorOptionsFlow:
        return SecurityMonitorOptionsFlow()


class SecurityMonitorOptionsFlow(OptionsFlowWithReload):
    """Lets small machines (e.g. a Raspberry Pi) skip the connection monitoring."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_MONITOR_CONNECTIONS, default=monitor_connections(self.config_entry)
                    ): bool,
                }
            ),
        )
