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

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await self.client.async_get_dashboard()
        except Exception as error:  # noqa: BLE001
            raise UpdateFailed(str(error)) from error


def reminder_count_for_child(data: dict[str, Any], child_id: int) -> int:
    for child in data.get("children", []):
        if int(child.get("id")) == int(child_id):
            if "reminder_pending_count" in child:
                return int(child["reminder_pending_count"])
            return sum(
                1
                for chore in child.get("chores", [])
                if chore.get("reminder_enabled") and chore.get("status") == "pending"
            )
    return 0


def household_reminder_count(data: dict[str, Any]) -> int:
    seen_occurrences: set[int] = set()
    count = 0
    for child in data.get("children", []):
        for chore in child.get("chores", []):
            occurrence_id = int(chore.get("occurrence_id"))
            if occurrence_id in seen_occurrences:
                continue
            seen_occurrences.add(occurrence_id)
            if (
                chore.get("assignment_kind") == "household"
                and chore.get("reminder_enabled")
                and chore.get("status") == "pending"
            ):
                count += 1
    return count
