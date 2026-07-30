from __future__ import annotations

import json

import aiohttp
import pytest
from aresponses import ResponsesMockServer
from custom_components.hallwarden.api import HallwardenApiClient


@pytest.mark.parametrize(
    ("method_name", "path"),
    [
        ("async_get_system", "/api/v1/system"),
        ("async_get_dashboard", "/api/v1/dashboard"),
    ],
)
async def test_get_methods_send_bearer_token(
    socket_enabled,
    aresponses: ResponsesMockServer,
    method_name: str,
    path: str,
):
    aresponses.add(
        "hallwarden.local:3000",
        path,
        "GET",
        aresponses.Response(
            status=200,
            text='{"ok": true}',
            headers={"Content-Type": "application/json"},
        ),
    )
    async with aiohttp.ClientSession() as session:
        client = HallwardenApiClient(
            session, "http://hallwarden.local:3000", "secret-token"
        )

        result = await getattr(client, method_name)()

    assert result == {"ok": True}
    request = aresponses.history[0].request
    assert request.headers["Authorization"] == "Bearer secret-token"
    assert request.headers["Accept"] == "application/json"


async def test_dashboard_forwards_client_timezone(socket_enabled, aresponses: ResponsesMockServer):
    aresponses.add(
        "hallwarden.local:3000",
        "/api/v1/dashboard",
        "GET",
        aresponses.Response(
            status=200,
            text='{"timezone": "America/Chicago"}',
            headers={"Content-Type": "application/json"},
        ),
    )
    async with aiohttp.ClientSession() as session:
        client = HallwardenApiClient(
            session, "http://hallwarden.local:3000", "secret-token"
        )

        result = await client.async_get_dashboard("America/Chicago")

    assert result == {"timezone": "America/Chicago"}
    request = aresponses.history[0].request
    assert request.query["timezone"] == "America/Chicago"


async def test_dashboard_forwards_include_completed(
    socket_enabled, aresponses: ResponsesMockServer
):
    aresponses.add(
        "hallwarden.local:3000",
        "/api/v1/dashboard",
        "GET",
        aresponses.Response(
            status=200,
            text='{"ok": true}',
            headers={"Content-Type": "application/json"},
        ),
    )
    async with aiohttp.ClientSession() as session:
        client = HallwardenApiClient(
            session, "http://hallwarden.local:3000", "secret-token"
        )

        result = await client.async_get_dashboard(
            "America/Chicago", include_completed=True
        )

    assert result == {"ok": True}
    request = aresponses.history[0].request
    assert request.query["timezone"] == "America/Chicago"
    assert request.query["include_completed"] == "true"


async def test_occurrence_detail_forwards_child_id(
    socket_enabled, aresponses: ResponsesMockServer, occurrence_payload
):
    aresponses.add(
        "hallwarden.local:3000",
        "/api/v1/occurrences/101",
        "GET",
        aresponses.Response(
            status=200,
            text=json.dumps(occurrence_payload),
            headers={"Content-Type": "application/json"},
        ),
    )
    async with aiohttp.ClientSession() as session:
        client = HallwardenApiClient(
            session, "http://hallwarden.local:3000", "secret-token"
        )

        result = await client.async_get_occurrence(101, 1)

    assert result == occurrence_payload
    request = aresponses.history[0].request
    assert request.query["child_id"] == "1"


async def test_checklist_update_posts_json(socket_enabled, aresponses: ResponsesMockServer):
    aresponses.add(
        "hallwarden.local:3000",
        "/api/v1/occurrences/101/checklist/201",
        "POST",
        aresponses.Response(
            status=200,
            text='{"ok": true}',
            headers={"Content-Type": "application/json"},
        ),
    )
    async with aiohttp.ClientSession() as session:
        client = HallwardenApiClient(
            session, "http://hallwarden.local:3000", "secret-token"
        )

        result = await client.async_update_checklist(101, 201, True)

    assert result == {"ok": True}
    request = aresponses.history[0].request
    assert await request.json() == {"checked": True}


async def test_complete_occurrence_posts_json(socket_enabled, aresponses: ResponsesMockServer):
    aresponses.add(
        "hallwarden.local:3000",
        "/api/v1/occurrences/101/complete",
        "POST",
        aresponses.Response(
            status=200,
            text='{"ok": true}',
            headers={"Content-Type": "application/json"},
        ),
    )
    async with aiohttp.ClientSession() as session:
        client = HallwardenApiClient(
            session, "http://hallwarden.local:3000", "secret-token"
        )

        result = await client.async_complete_occurrence(101, 1)

    assert result == {"ok": True}
    request = aresponses.history[0].request
    assert await request.json() == {"completed_by_child_id": 1}


@pytest.mark.parametrize("status", [401, 403])
async def test_auth_failures_raise_permission_error(
    socket_enabled, aresponses: ResponsesMockServer, status: int
):
    aresponses.add(
        "hallwarden.local:3000",
        "/api/v1/dashboard",
        "GET",
        aresponses.Response(status=status),
    )
    async with aiohttp.ClientSession() as session:
        client = HallwardenApiClient(
            session, "http://hallwarden.local:3000", "secret-token"
        )

        with pytest.raises(PermissionError):
            await client.async_get_dashboard()
