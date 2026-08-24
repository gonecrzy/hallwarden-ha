from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import HallwardenApiClient
from .const import CONF_API_TOKEN, CONF_API_URL, DOMAIN


class HallwardenConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        errors: dict[str, str] = {}

        if user_input is not None:
            api_url = user_input[CONF_API_URL].rstrip("/")
            await self.async_set_unique_id(api_url)
            self._abort_if_unique_id_configured()

            client = HallwardenApiClient(
                async_get_clientsession(self.hass), api_url, user_input[CONF_API_TOKEN]
            )
            try:
                system = await client.async_get_system()
                if int(system.get("api_version", 0)) != 1:
                    raise ConnectionError("unsupported Hallwarden API version")
            except PermissionError:
                errors["base"] = "invalid_auth"
            except ConnectionError:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title="Hallwarden",
                    data={
                        CONF_API_URL: api_url,
                        CONF_API_TOKEN: user_input[CONF_API_TOKEN],
                    },
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_API_URL): str,
                    vol.Required(CONF_API_TOKEN): str,
                }
            ),
            errors=errors,
        )
