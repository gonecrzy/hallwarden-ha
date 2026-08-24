from __future__ import annotations

from typing import Any

import pytest
from custom_components.hallwarden.const import DOMAIN
from homeassistant.exceptions import HomeAssistantError
from pytest_homeassistant_custom_component.common import MockConfigEntry


class FakeClient:
    def __init__(
        self, dashboard_payload: dict[str, Any], occurrence_payload: dict[str, Any]
    ) -> None:
        self.dashboard_payload = dashboard_payload
        self.occurrence_payload = occurrence_payload
        self.dashboard_calls: list[tuple[str | None, bool]] = []
        self.detail_calls: list[tuple[int, int]] = []
        self.checklist_calls: list[tuple[int, int, bool]] = []
        self.complete_calls: list[tuple[int, int]] = []

    async def async_get_system(self):
        return {"api_version": 1, "instance_id": "hallwarden-household-1"}

    async def async_get_ha_summary(self, timezone=None):
        return {"api_version": 1, "children": [], "household": {}}

    async def async_get_dashboard(self, timezone=None, include_completed=False):
        self.dashboard_calls.append((timezone, include_completed))
        return self.dashboard_payload

    async def async_get_occurrence(self, occurrence_id, child_id):
        self.detail_calls.append((occurrence_id, child_id))
        return self.occurrence_payload

    async def async_update_checklist(self, occurrence_id, item_id, checked):
        self.checklist_calls.append((occurrence_id, item_id, checked))
        return {"ok": True}

    async def async_complete_occurrence(self, occurrence_id, completed_by_child_id):
        self.complete_calls.append((occurrence_id, completed_by_child_id))
        return {"ok": True}


class FakeCoordinator:
    def __init__(self, client):
        self.client = client
        self.summary_refresh_calls = 0
        self.summary_refresh_error: Exception | None = None

    async def async_refresh_summary(self):
        self.summary_refresh_calls += 1
        if self.summary_refresh_error is not None:
            raise self.summary_refresh_error


async def add_loaded_entry(hass, entry_id: str, client: FakeClient):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"api_url": "http://hallwarden.local:3000", "api_token": "secret-token"},
        entry_id=entry_id,
    )
    entry.add_to_hass(hass)
    hass.data.setdefault(DOMAIN, {})[entry_id] = FakeCoordinator(client)
    return entry


async def test_get_dashboard_service_auto_picks_single_entry(
    hass, dashboard_payload, occurrence_payload
):
    client = FakeClient(dashboard_payload, occurrence_payload)
    await add_loaded_entry(hass, "abc123", client)

    from custom_components.hallwarden.services import async_setup_services

    async_setup_services(hass)
    response = await hass.services.async_call(
        DOMAIN,
        "get_dashboard",
        {"timezone": "America/Chicago", "include_completed": True},
        blocking=True,
        return_response=True,
    )

    assert response == dashboard_payload
    assert client.dashboard_calls == [("America/Chicago", True)]


async def test_get_occurrence_service_uses_ids(hass, dashboard_payload, occurrence_payload):
    client = FakeClient(dashboard_payload, occurrence_payload)
    await add_loaded_entry(hass, "abc123", client)

    from custom_components.hallwarden.services import async_setup_services

    async_setup_services(hass)
    response = await hass.services.async_call(
        DOMAIN,
        "get_occurrence",
        {"occurrence_id": 101, "child_id": 1},
        blocking=True,
        return_response=True,
    )

    assert response == occurrence_payload
    assert client.detail_calls == [(101, 1)]


async def test_update_checklist_service_returns_refreshed_detail(
    hass, dashboard_payload, occurrence_payload
):
    client = FakeClient(dashboard_payload, occurrence_payload)
    await add_loaded_entry(hass, "abc123", client)

    from custom_components.hallwarden.services import async_setup_services

    async_setup_services(hass)
    response = await hass.services.async_call(
        DOMAIN,
        "update_checklist",
        {"occurrence_id": 101, "item_id": 201, "child_id": 1, "checked": True},
        blocking=True,
        return_response=True,
    )

    assert response == occurrence_payload
    assert client.checklist_calls == [(101, 201, True)]
    assert client.detail_calls == [(101, 1)]
    assert hass.data[DOMAIN]["abc123"].summary_refresh_calls == 1


async def test_complete_occurrence_service_returns_refreshed_dashboard(
    hass, dashboard_payload, occurrence_payload
):
    client = FakeClient(dashboard_payload, occurrence_payload)
    await add_loaded_entry(hass, "abc123", client)

    from custom_components.hallwarden.services import async_setup_services

    async_setup_services(hass)
    response = await hass.services.async_call(
        DOMAIN,
        "complete_occurrence",
        {
            "occurrence_id": 101,
            "completed_by_child_id": 1,
            "timezone": "America/Chicago",
            "include_completed": True,
        },
        blocking=True,
        return_response=True,
    )

    assert response == dashboard_payload
    assert client.complete_calls == [(101, 1)]
    assert client.dashboard_calls == [("America/Chicago", True)]
    assert hass.data[DOMAIN]["abc123"].summary_refresh_calls == 1


@pytest.mark.parametrize(
    ("service", "data"),
    [
        (
            "update_checklist",
            {"occurrence_id": 101, "item_id": 201, "child_id": 1, "checked": True},
        ),
        ("complete_occurrence", {"occurrence_id": 101, "completed_by_child_id": 1}),
    ],
)
async def test_successful_mutation_preserves_response_when_summary_refresh_fails(
    hass, dashboard_payload, occurrence_payload, service, data, caplog
):
    client = FakeClient(dashboard_payload, occurrence_payload)
    await add_loaded_entry(hass, "abc123", client)
    coordinator = hass.data[DOMAIN]["abc123"]
    coordinator.summary_refresh_error = RuntimeError("summary unavailable")

    from custom_components.hallwarden.services import async_setup_services

    async_setup_services(hass)
    response = await hass.services.async_call(
        DOMAIN, service, data, blocking=True, return_response=True
    )

    assert response == (occurrence_payload if service == "update_checklist" else dashboard_payload)
    assert coordinator.summary_refresh_calls == 1
    assert "Hallwarden summary refresh after mutation failed" in caplog.text


@pytest.mark.parametrize(
    ("service", "data", "client_method"),
    [
        (
            "update_checklist",
            {"occurrence_id": 101, "item_id": 201, "child_id": 1, "checked": True},
            "async_update_checklist",
        ),
        (
            "complete_occurrence",
            {"occurrence_id": 101, "completed_by_child_id": 1},
            "async_complete_occurrence",
        ),
    ],
)
async def test_failed_mutation_does_not_refresh_coordinator(
    hass, dashboard_payload, occurrence_payload, service, data, client_method
):
    client = FakeClient(dashboard_payload, occurrence_payload)
    await add_loaded_entry(hass, "abc123", client)
    coordinator = hass.data[DOMAIN]["abc123"]

    async def fail_mutation(*args):
        raise RuntimeError("mutation failed")

    setattr(client, client_method, fail_mutation)

    from custom_components.hallwarden.services import async_setup_services

    async_setup_services(hass)
    with pytest.raises(RuntimeError, match="mutation failed"):
        await hass.services.async_call(DOMAIN, service, data, blocking=True, return_response=True)

    assert coordinator.summary_refresh_calls == 0


async def test_services_error_when_no_entry(hass):
    from custom_components.hallwarden.services import async_setup_services

    async_setup_services(hass)

    with pytest.raises(HomeAssistantError, match="No Hallwarden integration entry"):
        await hass.services.async_call(
            DOMAIN, "get_dashboard", {}, blocking=True, return_response=True
        )


async def test_services_error_when_multiple_entries(hass, dashboard_payload, occurrence_payload):
    await add_loaded_entry(hass, "first", FakeClient(dashboard_payload, occurrence_payload))
    await add_loaded_entry(hass, "second", FakeClient(dashboard_payload, occurrence_payload))

    from custom_components.hallwarden.services import async_setup_services

    async_setup_services(hass)

    with pytest.raises(HomeAssistantError, match="Multiple Hallwarden integration entries"):
        await hass.services.async_call(
            DOMAIN, "get_dashboard", {}, blocking=True, return_response=True
        )
