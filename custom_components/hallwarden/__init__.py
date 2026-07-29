from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import HallwardenApiClient
from .const import CONF_API_TOKEN, CONF_API_URL, DOMAIN, PLATFORMS
from .coordinator import HallwardenDataCoordinator, child_entity_key, instance_id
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
    migrate_child_reminder_entity_ids(hass, coordinator, entry.entry_id)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    async_setup_services(hass)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: HallwardenConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok


def migrate_child_reminder_entity_ids(
    hass: HomeAssistant, coordinator: HallwardenDataCoordinator, entry_id: str
) -> None:
    registry = er.async_get(hass)
    current_instance_id = instance_id(coordinator.data, entry_id)

    for child in coordinator.data.get("summary", {}).get("children", []):
        child_id = int(child["id"])
        entity_key = child_entity_key(child)
        _migrate_entity_id(
            registry,
            "sensor",
            f"{current_instance_id}_child_{child_id}_reminder_count",
            f"sensor.{entity_key}_chore_reminder_count",
        )
        _migrate_entity_id(
            registry,
            "binary_sensor",
            f"{current_instance_id}_child_{child_id}_reminders_pending",
            f"binary_sensor.{entity_key}_chore_reminders_pending",
        )


def _migrate_entity_id(
    registry: er.EntityRegistry, domain: str, unique_id: str, desired_entity_id: str
) -> None:
    current_entity_id = registry.async_get_entity_id(domain, DOMAIN, unique_id)
    if current_entity_id is None or current_entity_id == desired_entity_id:
        return
    if registry.async_get(desired_entity_id) is not None:
        return
    registry.async_update_entity(current_entity_id, new_entity_id=desired_entity_id)
