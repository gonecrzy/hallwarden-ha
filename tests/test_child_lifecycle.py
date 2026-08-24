from __future__ import annotations

from unittest.mock import patch

from custom_components.hallwarden.const import DOMAIN
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry


async def _setup_entry(hass, config_entry_data, system_payload, ha_summary_payload):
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
    return entry


async def test_added_child_creates_only_existing_reminder_entities(
    hass, config_entry_data, system_payload, ha_summary_payload
):
    entry = await _setup_entry(hass, config_entry_data, system_payload, ha_summary_payload)
    coordinator = entry.runtime_data
    added_child = {
        "id": 3,
        "entity_key": "child_3",
        "name": "Cleo",
        "color": "purple",
        "reminder_pending_count": 2,
        "overdue_count": 0,
        "required_pending_count": 2,
        "next_pending_titles": ["Tidy room"],
    }

    coordinator.async_set_updated_data(
        {
            "system": system_payload,
            "summary": {
                **ha_summary_payload,
                "children": [*ha_summary_payload["children"], added_child],
            },
        }
    )
    await hass.async_block_till_done()

    assert hass.states.get("sensor.child_3_chore_reminder_count").state == "2"
    assert hass.states.get("binary_sensor.child_3_chore_reminders_pending").state == "on"
    registry = er.async_get(hass)
    assert registry.async_get("sensor.child_3_chore_reminder_count").unique_id == (
        "hallwarden-household-1_child_3_reminder_count"
    )
    assert registry.async_get("binary_sensor.child_3_chore_reminders_pending").unique_id == (
        "hallwarden-household-1_child_3_reminders_pending"
    )


async def test_renamed_child_keeps_existing_entity_ids(
    hass, config_entry_data, system_payload, ha_summary_payload
):
    entry = await _setup_entry(hass, config_entry_data, system_payload, ha_summary_payload)
    coordinator = entry.runtime_data
    renamed_child = {**ha_summary_payload["children"][0], "name": "Avery"}

    coordinator.async_set_updated_data(
        {
            "system": system_payload,
            "summary": {
                **ha_summary_payload,
                "children": [renamed_child, ha_summary_payload["children"][1]],
            },
        }
    )
    await hass.async_block_till_done()

    assert hass.states.get("sensor.child_1_chore_reminder_count").attributes["friendly_name"] == (
        "Avery chore reminder count"
    )
    assert hass.states.get("binary_sensor.child_1_chore_reminders_pending").attributes[
        "friendly_name"
    ] == "Avery chore reminders pending"


async def test_deactivated_child_becomes_unavailable_and_reactivation_reuses_entities(
    hass, config_entry_data, system_payload, ha_summary_payload
):
    entry = await _setup_entry(hass, config_entry_data, system_payload, ha_summary_payload)
    coordinator = entry.runtime_data
    registry = er.async_get(hass)
    original_count = registry.async_get("sensor.child_2_chore_reminder_count")
    original_pending = registry.async_get("binary_sensor.child_2_chore_reminders_pending")

    coordinator.async_set_updated_data(
        {
            "system": system_payload,
            "summary": {**ha_summary_payload, "children": [ha_summary_payload["children"][0]]},
        }
    )
    await hass.async_block_till_done()

    assert hass.states.get("sensor.child_2_chore_reminder_count").state == "unavailable"
    assert hass.states.get("binary_sensor.child_2_chore_reminders_pending").state == "unavailable"

    coordinator.async_set_updated_data({"system": system_payload, "summary": ha_summary_payload})
    await hass.async_block_till_done()

    assert registry.async_get("sensor.child_2_chore_reminder_count").id == original_count.id
    assert (
        registry.async_get("binary_sensor.child_2_chore_reminders_pending").id
        == original_pending.id
    )
    assert hass.states.get("sensor.child_2_chore_reminder_count").state == "0"
    assert hass.states.get("binary_sensor.child_2_chore_reminders_pending").state == "off"
