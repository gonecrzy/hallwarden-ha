from __future__ import annotations

from typing import Any

import aiohttp


class HallwardenApiClient:
    def __init__(self, session: aiohttp.ClientSession, api_url: str, api_token: str) -> None:
        self._session = session
        self._api_url = api_url.rstrip("/")
        self._api_token = api_token

    async def async_get_dashboard(self) -> dict[str, Any]:
        async with self._session.get(
            f"{self._api_url}/api/v1/dashboard",
            headers={
                "Accept": "application/json",
                "Authorization": f"Bearer {self._api_token}",
            },
        ) as response:
            if response.status in (401, 403):
                raise PermissionError("invalid API token")
            if response.status >= 400:
                raise ConnectionError(f"dashboard request failed: {response.status}")
            return await response.json()
