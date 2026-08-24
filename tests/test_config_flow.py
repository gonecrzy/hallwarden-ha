from __future__ import annotations

from unittest.mock import patch

from custom_components.hallwarden.const import DOMAIN
from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry


async def test_config_flow_success(hass, config_entry_data, system_payload):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM

    with patch(
        "custom_components.hallwarden.config_flow.HallwardenApiClient.async_get_system",
        return_value=system_payload,
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], user_input=config_entry_data
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Hallwarden"
    assert result["data"] == config_entry_data


async def test_config_flow_invalid_auth(hass, config_entry_data):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    with patch(
        "custom_components.hallwarden.config_flow.HallwardenApiClient.async_get_system",
        side_effect=PermissionError,
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], user_input=config_entry_data
        )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "invalid_auth"}


async def test_config_flow_cannot_connect(hass, config_entry_data):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    with patch(
        "custom_components.hallwarden.config_flow.HallwardenApiClient.async_get_system",
        side_effect=ConnectionError,
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], user_input=config_entry_data
        )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}


async def test_config_flow_rejects_a_second_hallwarden_entry(hass, config_entry_data):
    existing_entry = MockConfigEntry(
        domain=DOMAIN, data=config_entry_data, entry_id="existing-entry"
    )
    existing_entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"
    assert existing_entry.data == config_entry_data
