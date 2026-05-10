from __future__ import annotations

from custom_components.hallwarden.coordinator import HallwardenDataCoordinator


async def test_coordinator_fetches_dashboard(hass, dashboard_payload):
    class FakeClient:
        async def async_get_dashboard(self):
            return dashboard_payload

    coordinator = HallwardenDataCoordinator(hass, FakeClient())
    await coordinator.async_refresh()

    assert coordinator.data == dashboard_payload


async def test_reminder_counts_by_child(dashboard_payload):
    from custom_components.hallwarden.coordinator import reminder_count_for_child

    assert reminder_count_for_child(dashboard_payload, 1) == 1
    assert reminder_count_for_child(dashboard_payload, 2) == 0


async def test_household_reminder_count(dashboard_payload):
    from custom_components.hallwarden.coordinator import household_reminder_count

    dashboard_payload["children"][0]["chores"].append(
        {
            "occurrence_id": 201,
            "title": "Take out trash",
            "assignment_kind": "household",
            "status": "pending",
            "has_checklist": False,
            "can_complete": True,
            "reminder_enabled": True,
        }
    )

    assert household_reminder_count(dashboard_payload) == 1
