from __future__ import annotations

from custom_components.hallwarden.coordinator import HallwardenDataCoordinator


async def test_coordinator_fetches_system_and_summary(hass, system_payload, ha_summary_payload):
    class FakeClient:
        async def async_get_system(self):
            return system_payload

        async def async_get_ha_summary(self, timezone=None):
            return ha_summary_payload

    coordinator = HallwardenDataCoordinator(hass, FakeClient())
    await coordinator.async_refresh()

    assert coordinator.data == {"system": system_payload, "summary": ha_summary_payload}


async def test_coordinator_rejects_unsupported_api_version(
    hass, system_payload, ha_summary_payload
):
    class FakeClient:
        async def async_get_system(self):
            return {**system_payload, "api_version": 2}

        async def async_get_ha_summary(self, timezone=None):
            return ha_summary_payload

    coordinator = HallwardenDataCoordinator(hass, FakeClient())

    await coordinator.async_refresh()

    assert coordinator.last_update_success is False
    assert coordinator.data is None


async def test_reminder_counts_by_child(ha_summary_payload, system_payload):
    from custom_components.hallwarden.coordinator import reminder_count_for_child

    data = {"system": system_payload, "summary": ha_summary_payload}
    assert reminder_count_for_child(data, 1) == 1
    assert reminder_count_for_child(data, 2) == 0


async def test_household_reminder_count(ha_summary_payload, system_payload):
    from custom_components.hallwarden.coordinator import household_reminder_count

    data = {"system": system_payload, "summary": ha_summary_payload}
    assert household_reminder_count(data) == 1


async def test_coordinator_requests_summary_using_home_assistant_timezone(
    hass, system_payload, ha_summary_payload
):
    requested_timezones = []
    hass.config.time_zone = "America/Denver"

    class FakeClient:
        async def async_get_system(self):
            return system_payload

        async def async_get_ha_summary(self, timezone=None):
            requested_timezones.append(timezone)
            return ha_summary_payload

    coordinator = HallwardenDataCoordinator(hass, FakeClient())
    await coordinator.async_refresh()

    assert requested_timezones == ["America/Denver"]
