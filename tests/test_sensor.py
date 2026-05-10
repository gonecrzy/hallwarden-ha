from __future__ import annotations

from unittest.mock import patch

from custom_components.hallwarden.const import DOMAIN
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry


async def test_child_and_household_count_sensors(
    hass, config_entry_data, system_payload, ha_summary_payload
):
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

    ava = hass.states.get("sensor.ava_chore_reminder_count")
    household = hass.states.get("sensor.household_chore_reminder_count")

    assert ava is not None
    assert ava.state == "1"
    assert household is not None
    assert household.state == "1"

    registry = er.async_get(hass)
    ava_registry = registry.async_get("sensor.ava_chore_reminder_count")
    household_registry = registry.async_get("sensor.household_chore_reminder_count")
    assert ava_registry is not None
    assert ava_registry.unique_id == "hallwarden-household-1_child_1_reminder_count"
    assert household_registry is not None
    assert household_registry.unique_id == "hallwarden-household-1_household_reminder_count"
