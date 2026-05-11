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

    async def async_get_dashboard(self) -> dict[str, Any]:
        return await self._get_json("/api/v1/dashboard")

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
