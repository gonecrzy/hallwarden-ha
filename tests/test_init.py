from __future__ import annotations

from unittest.mock import patch

from custom_components.hallwarden.const import DOMAIN
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry


async def test_setup_and_unload_entry(hass, config_entry_data, system_payload, ha_summary_payload):
    entry = MockConfigEntry(domain=DOMAIN, data=config_entry_data, entry_id="abc123")
    entry.add_to_hass(hass)

    with (
        patch(
            "custom_components.hallwarden.api.HallwardenApiClient.async_get_system",
            return_value=system_payload,
        ),
        patch(
            "custom_components.hallwarden.api.HallwardenApiClient.async_get_ha_summary",
            return_value=ha_summary_payload,
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_setup_migrates_name_derived_child_reminder_entity_ids(
    hass, config_entry_data, system_payload, ha_summary_payload
):
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "sensor",
        DOMAIN,
        "hallwarden-household-1_child_2_reminder_count",
        suggested_object_id="ben_chore_reminder_count",
    )
    registry.async_get_or_create(
        "binary_sensor",
        DOMAIN,
        "hallwarden-household-1_child_2_reminders_pending",
        suggested_object_id="ben_chore_reminders_pending",
    )

    entry = MockConfigEntry(domain=DOMAIN, data=config_entry_data, entry_id="abc123")
    entry.add_to_hass(hass)

    with (
        patch(
            "custom_components.hallwarden.api.HallwardenApiClient.async_get_system",
            return_value=system_payload,
        ),
        patch(
            "custom_components.hallwarden.api.HallwardenApiClient.async_get_ha_summary",
            return_value=ha_summary_payload,
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert registry.async_get("sensor.ben_chore_reminder_count") is None
    assert registry.async_get("binary_sensor.ben_chore_reminders_pending") is None
    assert registry.async_get("sensor.child_2_chore_reminder_count") is not None
    assert registry.async_get("binary_sensor.child_2_chore_reminders_pending") is not None
