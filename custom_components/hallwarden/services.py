from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN
from .coordinator import HallwardenDataCoordinator

SERVICE_GET_DASHBOARD = "get_dashboard"
SERVICE_GET_OCCURRENCE = "get_occurrence"
SERVICE_UPDATE_CHECKLIST = "update_checklist"
SERVICE_COMPLETE_OCCURRENCE = "complete_occurrence"
_LOGGER = logging.getLogger(__name__)


def _coordinator(hass: HomeAssistant) -> HallwardenDataCoordinator:
    entries = list(hass.data.get(DOMAIN, {}).values())
    if not entries:
        raise HomeAssistantError("No Hallwarden integration entry is loaded")
    if len(entries) > 1:
        raise HomeAssistantError("Multiple Hallwarden integration entries are loaded")
    return entries[0]


def _optional_timezone(call: ServiceCall) -> str | None:
    timezone = call.data.get("timezone")
    return str(timezone) if timezone else None


def _include_completed(call: ServiceCall) -> bool:
    return bool(call.data.get("include_completed", False))


async def _refresh_summary_after_mutation(coordinator: HallwardenDataCoordinator) -> None:
    try:
        await coordinator.async_refresh_summary()
    except Exception:  # noqa: BLE001
        _LOGGER.warning("Hallwarden summary refresh after mutation failed", exc_info=True)


async def _get_dashboard(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    coordinator = _coordinator(hass)
    return await coordinator.client.async_get_dashboard(
        _optional_timezone(call), include_completed=_include_completed(call)
    )


async def _get_occurrence(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    coordinator = _coordinator(hass)
    return await coordinator.client.async_get_occurrence(
        int(call.data["occurrence_id"]), int(call.data["child_id"])
    )


async def _update_checklist(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    coordinator = _coordinator(hass)
    occurrence_id = int(call.data["occurrence_id"])
    child_id = int(call.data["child_id"])
    await coordinator.client.async_update_checklist(
        occurrence_id,
        int(call.data["item_id"]),
        bool(call.data["checked"]),
    )
    response = await coordinator.client.async_get_occurrence(occurrence_id, child_id)
    await _refresh_summary_after_mutation(coordinator)
    return response


async def _complete_occurrence(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
    coordinator = _coordinator(hass)
    await coordinator.client.async_complete_occurrence(
        int(call.data["occurrence_id"]),
        int(call.data["completed_by_child_id"]),
    )
    response = await coordinator.client.async_get_dashboard(
        _optional_timezone(call), include_completed=_include_completed(call)
    )
    await _refresh_summary_after_mutation(coordinator)
    return response


def async_setup_services(hass: HomeAssistant) -> None:
    if hass.services.has_service(DOMAIN, SERVICE_GET_DASHBOARD):
        return

    async def handle_get_dashboard(call: ServiceCall) -> dict[str, Any]:
        return await _get_dashboard(hass, call)

    async def handle_get_occurrence(call: ServiceCall) -> dict[str, Any]:
        return await _get_occurrence(hass, call)

    async def handle_update_checklist(call: ServiceCall) -> dict[str, Any]:
        return await _update_checklist(hass, call)

    async def handle_complete_occurrence(call: ServiceCall) -> dict[str, Any]:
        return await _complete_occurrence(hass, call)

    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_DASHBOARD,
        handle_get_dashboard,
        schema=vol.Schema(
            {
                vol.Optional("timezone"): cv.string,
                vol.Optional("include_completed"): cv.boolean,
            }
        ),
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_OCCURRENCE,
        handle_get_occurrence,
        schema=vol.Schema(
            {
                vol.Required("occurrence_id"): cv.positive_int,
                vol.Required("child_id"): cv.positive_int,
            }
        ),
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_UPDATE_CHECKLIST,
        handle_update_checklist,
        schema=vol.Schema(
            {
                vol.Required("occurrence_id"): cv.positive_int,
                vol.Required("item_id"): cv.positive_int,
                vol.Required("child_id"): cv.positive_int,
                vol.Required("checked"): cv.boolean,
            }
        ),
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_COMPLETE_OCCURRENCE,
        handle_complete_occurrence,
        schema=vol.Schema(
            {
                vol.Required("occurrence_id"): cv.positive_int,
                vol.Required("completed_by_child_id"): cv.positive_int,
                vol.Optional("timezone"): cv.string,
                vol.Optional("include_completed"): cv.boolean,
            }
        ),
        supports_response=SupportsResponse.ONLY,
    )
