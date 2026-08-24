from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import (
    HallwardenDataCoordinator,
    child_entity_key,
    child_is_active,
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
    entities: list[BinarySensorEntity] = [
        HouseholdReminderPendingBinarySensor(coordinator, entry.entry_id)
    ]
    known_child_ids: set[int] = set()
    for child in coordinator.data.get("summary", {}).get("children", []):
        entities.append(ChildReminderPendingBinarySensor(coordinator, entry.entry_id, child))
        known_child_ids.add(int(child["id"]))
    async_add_entities(entities)

    def async_add_new_child_entities() -> None:
        new_entities = []
        for child in coordinator.data.get("summary", {}).get("children", []):
            child_id = int(child["id"])
            if child_id in known_child_ids:
                continue
            known_child_ids.add(child_id)
            new_entities.append(
                ChildReminderPendingBinarySensor(coordinator, entry.entry_id, child)
            )
        if new_entities:
            async_add_entities(new_entities)

    entry.async_on_unload(coordinator.async_add_listener(async_add_new_child_entities))


class ChildReminderPendingBinarySensor(
    CoordinatorEntity[HallwardenDataCoordinator], BinarySensorEntity
):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_icon = "mdi:clipboard-alert-outline"

    def __init__(
        self, coordinator: HallwardenDataCoordinator, entry_id: str, child: dict[str, Any]
    ) -> None:
        super().__init__(coordinator)
        self._child_id = int(child["id"])
        self._fallback_name = str(child["name"])
        self.internal_integration_suggested_object_id = (
            f"{child_entity_key(child)}_chore_reminders_pending"
        )
        self._attr_unique_id = (
            f"{instance_id(coordinator.data, entry_id)}_child_{self._child_id}_reminders_pending"
        )

    @property
    def name(self) -> str:
        child_name = child_name_for_child(
            self.coordinator.data, self._child_id, self._fallback_name
        )
        return f"{child_name} chore reminders pending"

    @property
    def available(self) -> bool:
        return super().available and child_is_active(self.coordinator.data, self._child_id)

    @property
    def is_on(self) -> bool:
        return reminder_count_for_child(self.coordinator.data, self._child_id) > 0


class HouseholdReminderPendingBinarySensor(
    CoordinatorEntity[HallwardenDataCoordinator], BinarySensorEntity
):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_icon = "mdi:home-alert-outline"
    _attr_name = "Household chore reminders pending"

    def __init__(self, coordinator: HallwardenDataCoordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{instance_id(coordinator.data, entry_id)}_household_reminders_pending"
        )

    @property
    def is_on(self) -> bool:
        return household_reminder_count(self.coordinator.data) > 0
