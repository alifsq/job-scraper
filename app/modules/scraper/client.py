from __future__ import annotations

import asyncio
import logging
from types import TracebackType
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class ScraperClient:
    """HTTPX client for fetching scraper responses with bounded retries."""

    def __init__(
        self,
        timeout: float | None = None,
        max_retries: int | None = None,
        headers: dict[str, str] | None = None,
    ):
        self.timeout = settings.request_timeout if timeout is None else timeout
        self.max_retries = (
            settings.scraper_max_retries if max_retries is None else max_retries
        )
        if self.max_retries < 0:
            raise ValueError("max_retries must be zero or greater")

        self.headers = headers if headers is not None else {
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        }
        self._client: httpx.AsyncClient | None = None

    def _create_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            timeout=self.timeout,
            headers=self.headers,
            follow_redirects=True,
        )

    async def __aenter__(self) -> ScraperClient:
        if self._client is not None:
            raise RuntimeError("ScraperClient is already open")
        self._client = self._create_client()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        client = self._client
        self._client = None
        if client is not None:
            await client.aclose()

    async def _get_with_retries(
        self,
        client: httpx.AsyncClient,
        url: str,
        **kwargs: Any,
    ) -> httpx.Response:
        total_attempts = self.max_retries + 1

        for attempt in range(1, total_attempts + 1):
            try:
                response = await client.get(url, **kwargs)
                response.raise_for_status()
                return response
            except httpx.HTTPStatusError as exc:
                retryable = exc.response.status_code in {408, 429} or (
                    exc.response.status_code >= 500
                )
                if not retryable or attempt == total_attempts:
                    raise
                failure = str(exc)
            except httpx.TransportError as exc:
                if attempt == total_attempts:
                    raise
                failure = str(exc)

            delay = 2 ** (attempt - 1)
            logger.warning(
                "GET %s failed (attempt %d/%d): %s; retrying in %d seconds",
                url,
                attempt,
                total_attempts,
                failure,
                delay,
            )
            await asyncio.sleep(delay)

        raise RuntimeError("GET retry loop exited unexpectedly")

    async def get(self, url: str, **kwargs: Any) -> httpx.Response:
        if self._client is not None:
            return await self._get_with_retries(self._client, url, **kwargs)

        async with self._create_client() as client:
            return await self._get_with_retries(client, url, **kwargs)

    async def get_json(self, url: str, **kwargs: Any) -> Any:
        response = await self.get(url, **kwargs)
        return response.json()

    async def get_text(self, url: str, **kwargs: Any) -> str:
        response = await self.get(url, **kwargs)
        return response.text
