from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import HallwardenApiClient
from .const import CONF_API_TOKEN, CONF_API_URL, DOMAIN, PLATFORMS
from .coordinator import HallwardenDataCoordinator
from .services import async_setup_services

type HallwardenConfigEntry = ConfigEntry[HallwardenDataCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: HallwardenConfigEntry) -> bool:
    client = HallwardenApiClient(
        async_get_clientsession(hass), entry.data[CONF_API_URL], entry.data[CONF_API_TOKEN]
    )
    coordinator = HallwardenDataCoordinator(hass, client, entry)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    async_setup_services(hass)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: HallwardenConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok
