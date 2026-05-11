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
def occurrence_payload():
    return {
        "occurrence_id": 101,
        "title": "Unload dishwasher",
        "status": "pending",
        "assigned_child_id": 1,
        "is_household": False,
        "can_complete": False,
        "checklist": [
            {"id": 201, "label": "Top rack", "required": True, "completed": False},
            {"id": 202, "label": "Bottom rack", "required": True, "completed": False},
        ],
    }


@pytest.fixture
def system_payload():
    return {
        "app_name": "Hallwarden",
        "app_version": "0.1.0",
        "api_version": 1,
        "instance_id": "hallwarden-household-1",
        "date": "2026-05-10",
        "timezone": "America/Chicago",
        "features": {
            "dashboard": True,
            "ha_summary": True,
            "checklist_actions": True,
            "occurrence_completion": True,
        },
    }


@pytest.fixture
def ha_summary_payload():
    return {
        "api_version": 1,
        "instance_id": "hallwarden-household-1",
        "date": "2026-05-10",
        "timezone": "America/Chicago",
        "household": {
            "entity_key": "household",
            "reminder_pending_count": 1,
            "overdue_count": 0,
        },
        "children": [
            {
                "id": 1,
                "entity_key": "child_1",
                "name": "Ava",
                "color": "blue",
                "reminder_pending_count": 1,
                "overdue_count": 0,
                "required_pending_count": 2,
                "next_pending_titles": ["Unload dishwasher"],
            },
            {
                "id": 2,
                "entity_key": "child_2",
                "name": "Ben",
                "color": "green",
                "reminder_pending_count": 0,
                "overdue_count": 0,
                "required_pending_count": 0,
                "next_pending_titles": [],
            },
        ],
    }


@pytest.fixture
def config_entry_data():
    return {
        "api_url": "http://hallwarden.local:3000",
        "api_token": "secret-token",
    }
