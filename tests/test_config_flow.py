from __future__ import annotations

from unittest.mock import patch

from custom_components.hallwarden.const import DOMAIN
from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType


async def test_config_flow_success(hass, config_entry_data, dashboard_payload):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM

    with patch(
        "custom_components.hallwarden.config_flow.HallwardenApiClient.async_get_dashboard",
        return_value=dashboard_payload,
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
        "custom_components.hallwarden.config_flow.HallwardenApiClient.async_get_dashboard",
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
        "custom_components.hallwarden.config_flow.HallwardenApiClient.async_get_dashboard",
        side_effect=ConnectionError,
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], user_input=config_entry_data
        )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}
