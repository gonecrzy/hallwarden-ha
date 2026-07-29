from __future__ import annotations

from unittest.mock import patch

from custom_components.hallwarden.const import DOMAIN
from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry


async def test_child_and_household_problem_binary_sensors(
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

    ava = hass.states.get("binary_sensor.ava_chore_reminders_pending")
    ava_by_key = hass.states.get("binary_sensor.child_1_chore_reminders_pending")
    ben_by_key = hass.states.get("binary_sensor.child_2_chore_reminders_pending")
    household = hass.states.get("binary_sensor.household_chore_reminders_pending")

    assert ava is None
    assert ava_by_key is not None
    assert ava_by_key.state == "on"
    assert ava_by_key.attributes["friendly_name"] == "Ava chore reminders pending"
    assert ava_by_key.attributes["device_class"] == BinarySensorDeviceClass.PROBLEM
    assert ben_by_key is not None
    assert ben_by_key.state == "off"
    assert ben_by_key.attributes["friendly_name"] == "Ben chore reminders pending"
    assert household is not None
    assert household.state == "on"

    registry = er.async_get(hass)
    ava_registry = registry.async_get("binary_sensor.child_1_chore_reminders_pending")
    household_registry = registry.async_get("binary_sensor.household_chore_reminders_pending")
    assert ava_registry is not None
    assert ava_registry.unique_id == "hallwarden-household-1_child_1_reminders_pending"
    assert household_registry is not None
    assert household_registry.unique_id == "hallwarden-household-1_household_reminders_pending"
