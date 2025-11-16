import asyncio
from datetime import datetime, timezone
from typing import Optional

import httpx

from app.config import Settings
from app.exceptions import (
    ProviderResponseError,
    ProviderUnavailableError,
    QuoteNotFoundError,
)
from app.models import ExchangeQuote


class AwesomeAPIClient:
    """Client used to retrieve currency quotes from AwesomeAPI."""

    def __init__(self, settings: Settings):
        self._base_url = settings.provider_base_url.rstrip("/")
        self._timeout = httpx.Timeout(settings.http_timeout_seconds)
        self._max_retries = max(0, settings.http_max_retries)

    async def fetch_quote(self, from_currency: str, to_currency: str) -> ExchangeQuote:
        pair = f"{from_currency.upper()}-{to_currency.upper()}"
        url = f"{self._base_url}/{pair}"
        last_exc: Optional[Exception] = None

        for attempt in range(self._max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self._timeout) as client:
                    response = await client.get(url)
                response.raise_for_status()
                data = response.json()
                return self._parse_response(data, from_currency, to_currency)
            except httpx.TimeoutException as exc:
                last_exc = exc
            except httpx.HTTPStatusError as exc:
                # 404 returned by provider when pair is invalid
                if exc.response.status_code == 404:
                    raise QuoteNotFoundError(
                        f"Provider does not support pair {pair}"
                    ) from exc
                last_exc = exc
            except httpx.HTTPError as exc:
                last_exc = exc

            if attempt < self._max_retries:
                await asyncio.sleep(min(0.25 * (attempt + 1), 1.0))

        raise ProviderUnavailableError(str(last_exc) if last_exc else None)

    def _parse_response(
        self, payload: dict, from_currency: str, to_currency: str
    ) -> ExchangeQuote:
        key = f"{from_currency.upper()}{to_currency.upper()}"
        if key not in payload:
            raise QuoteNotFoundError(f"No quote returned for {key}")

        data = payload[key]
        try:
            sell_value = float(data.get("ask"))
            buy_value = float(data.get("bid"))
        except (TypeError, ValueError) as exc:
            raise ProviderResponseError("Provider returned invalid price data") from exc

        date_str = data.get("create_date") or data.get("timestamp")
        timestamp = self._parse_timestamp(date_str)

        return ExchangeQuote(
            sell=sell_value,
            buy=buy_value,
            date=timestamp,
        )

    def _parse_timestamp(self, raw: Optional[str]) -> datetime:
        if not raw:
            return datetime.now(tz=timezone.utc).replace(tzinfo=None)

        if raw.isdigit():
            try:
                return datetime.fromtimestamp(int(raw), tz=timezone.utc).replace(
                    tzinfo=None
                )
            except (ValueError, OSError) as exc:
                raise ProviderResponseError("Invalid timestamp value") from exc

        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S.%f"):
            try:
                return datetime.strptime(raw, fmt)
            except ValueError:
                continue

        raise ProviderResponseError("Timestamp format not supported")


