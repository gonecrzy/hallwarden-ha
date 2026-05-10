from __future__ import annotations

from unittest.mock import patch

from custom_components.hallwarden.const import DOMAIN
from homeassistant.config_entries import ConfigEntryState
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
