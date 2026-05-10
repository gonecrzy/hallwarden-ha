from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    return enable_custom_integrations


@pytest.fixture
async def mock_setup_entry(hass):
    return True


@pytest.fixture
def dashboard_payload():
    return {
        "date": "2026-05-10",
        "timezone": "America/Chicago",
        "children": [
            {
                "id": 1,
                "name": "Ava",
                "color": "blue",
                "pending_count": 2,
                "completed_count": 0,
                "reminder_pending_count": 1,
                "chores": [
                    {
                        "occurrence_id": 101,
                        "title": "Unload dishwasher",
                        "assignment_kind": "child",
                        "status": "pending",
                        "has_checklist": True,
                        "can_complete": False,
                        "reminder_enabled": True,
                    },
                    {
                        "occurrence_id": 102,
                        "title": "Feed dog",
                        "assignment_kind": "child",
                        "status": "pending",
                        "has_checklist": False,
                        "can_complete": True,
                        "reminder_enabled": False,
                    },
                ],
            },
            {
                "id": 2,
                "name": "Ben",
                "color": "green",
                "pending_count": 1,
                "completed_count": 0,
                "reminder_pending_count": 0,
                "chores": [],
            },
        ],
    }


@pytest.fixture
def config_entry_data():
    return {
        "api_url": "http://hallwarden.local:3000",
        "api_token": "secret-token",
    }
