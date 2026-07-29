from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import (
    HallwardenDataCoordinator,
    child_entity_key,
    child_name_for_child,
    household_reminder_count,
    instance_id,
    reminder_count_for_child,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: HallwardenDataCoordinator = entry.runtime_data
    entities: list[SensorEntity] = [HouseholdReminderCountSensor(coordinator, entry.entry_id)]
    for child in coordinator.data.get("summary", {}).get("children", []):
        entities.append(ChildReminderCountSensor(coordinator, entry.entry_id, child))
    async_add_entities(entities)


class ChildReminderCountSensor(CoordinatorEntity[HallwardenDataCoordinator], SensorEntity):
    _attr_icon = "mdi:clipboard-alert-outline"

    def __init__(
        self, coordinator: HallwardenDataCoordinator, entry_id: str, child: dict[str, Any]
    ) -> None:
        super().__init__(coordinator)
        self._child_id = int(child["id"])
        self._fallback_name = str(child["name"])
        self.internal_integration_suggested_object_id = (
            f"{child_entity_key(child)}_chore_reminder_count"
        )
        self._attr_unique_id = (
            f"{instance_id(coordinator.data, entry_id)}_child_{self._child_id}_reminder_count"
        )

    @property
    def name(self) -> str:
        child_name = child_name_for_child(
            self.coordinator.data, self._child_id, self._fallback_name
        )
        return f"{child_name} chore reminder count"

    @property
    def native_value(self) -> int:
        return reminder_count_for_child(self.coordinator.data, self._child_id)


class HouseholdReminderCountSensor(CoordinatorEntity[HallwardenDataCoordinator], SensorEntity):
    _attr_icon = "mdi:home-alert-outline"
    _attr_name = "Household chore reminder count"

    def __init__(self, coordinator: HallwardenDataCoordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{instance_id(coordinator.data, entry_id)}_household_reminder_count"
        )

    @property
    def native_value(self) -> int:
        return household_reminder_count(self.coordinator.data)
