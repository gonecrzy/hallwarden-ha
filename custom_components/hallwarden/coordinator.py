from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import HallwardenApiClient
from .const import DOMAIN

SCAN_INTERVAL = timedelta(seconds=30)
_LOGGER = logging.getLogger(__name__)


class HallwardenDataCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(
        self,
        hass: HomeAssistant,
        client: HallwardenApiClient,
        config_entry: ConfigEntry | None = None,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=SCAN_INTERVAL,
        )
        self.client = client

    async def async_refresh_summary(self) -> None:
        """Refresh mutable reminder state without refetching immutable system metadata."""
        try:
            summary = await self.client.async_get_ha_summary(self.hass.config.time_zone)
        except Exception as error:  # noqa: BLE001
            raise UpdateFailed(str(error)) from error

        if self.data is None:
            await self.async_refresh()
            return

        self.async_set_updated_data({"system": self.data["system"], "summary": summary})

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            system = await self.client.async_get_system()
            if int(system.get("api_version", 0)) != 1:
                raise UpdateFailed("unsupported Hallwarden API version")
            summary = await self.client.async_get_ha_summary(self.hass.config.time_zone)
            return {"system": system, "summary": summary}
        except PermissionError as error:
            raise UpdateFailed("invalid Hallwarden API token") from error
        except Exception as error:  # noqa: BLE001
            raise UpdateFailed(str(error)) from error


def _summary(data: dict[str, Any]) -> dict[str, Any]:
    return data.get("summary", data)


def reminder_count_for_child(data: dict[str, Any], child_id: int) -> int:
    for child in _summary(data).get("children", []):
        if int(child.get("id")) == int(child_id):
            return int(child.get("reminder_pending_count", 0))
    return 0


def child_name_for_child(data: dict[str, Any], child_id: int, fallback: str) -> str:
    for child in _summary(data).get("children", []):
        if int(child.get("id")) == int(child_id):
            return str(child.get("name") or fallback)
    return fallback


def child_is_active(data: dict[str, Any], child_id: int) -> bool:
    return any(
        int(child.get("id")) == int(child_id)
        for child in _summary(data).get("children", [])
    )


def child_entity_key(child: dict[str, Any]) -> str:
    child_id = int(child["id"])
    return str(child.get("entity_key") or f"child_{child_id}")


def household_reminder_count(data: dict[str, Any]) -> int:
    return int(_summary(data).get("household", {}).get("reminder_pending_count", 0))


def instance_id(data: dict[str, Any], fallback: str) -> str:
    return str(data.get("system", {}).get("instance_id") or fallback)
