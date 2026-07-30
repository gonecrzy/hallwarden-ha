from __future__ import annotations

from typing import Any

import aiohttp


class HallwardenApiClient:
    def __init__(self, session: aiohttp.ClientSession, api_url: str, api_token: str) -> None:
        self._session = session
        self._api_url = api_url.rstrip("/")
        self._api_token = api_token

    async def async_get_system(self) -> dict[str, Any]:
        return await self._get_json("/api/v1/system")

    async def async_get_ha_summary(self, timezone: str | None = None) -> dict[str, Any]:
        params = {"timezone": timezone} if timezone else None
        return await self._get_json("/api/v1/ha/summary", params=params)

    async def async_get_dashboard(
        self, timezone: str | None = None, include_completed: bool = False
    ) -> dict[str, Any]:
        params = {}
        if timezone:
            params["timezone"] = timezone
        if include_completed:
            params["include_completed"] = "true"
        return await self._get_json("/api/v1/dashboard", params=params)

    async def async_get_occurrence(self, occurrence_id: int, child_id: int) -> dict[str, Any]:
        return await self._get_json(
            f"/api/v1/occurrences/{occurrence_id}", params={"child_id": str(child_id)}
        )

    async def async_update_checklist(
        self, occurrence_id: int, item_id: int, checked: bool
    ) -> dict[str, Any]:
        return await self._post_json(
            f"/api/v1/occurrences/{occurrence_id}/checklist/{item_id}",
            {"checked": checked},
        )

    async def async_complete_occurrence(
        self, occurrence_id: int, completed_by_child_id: int
    ) -> dict[str, Any]:
        return await self._post_json(
            f"/api/v1/occurrences/{occurrence_id}/complete",
            {"completed_by_child_id": completed_by_child_id},
        )

    async def _get_json(self, path: str, params: dict[str, str] | None = None) -> dict[str, Any]:
        async with self._session.get(
            f"{self._api_url}{path}",
            params=params,
            headers={
                "Accept": "application/json",
                "Authorization": f"Bearer {self._api_token}",
            },
        ) as response:
            if response.status in (401, 403):
                raise PermissionError("invalid API token")
            if response.status >= 400:
                raise ConnectionError(f"{path} request failed: {response.status}")
            return await response.json()

    async def _post_json(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        async with self._session.post(
            f"{self._api_url}{path}",
            json=payload,
            headers={
                "Accept": "application/json",
                "Authorization": f"Bearer {self._api_token}",
            },
        ) as response:
            if response.status in (401, 403):
                raise PermissionError("invalid API token")
            if response.status >= 400:
                raise ConnectionError(f"{path} request failed: {response.status}")
            if response.content_length == 0:
                return {}
            return await response.json()
