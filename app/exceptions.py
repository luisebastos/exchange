from typing import Optional

from fastapi import status


class ExchangeError(Exception):
    """Base class for domain errors raised by the exchange service."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    detail: str = "Unexpected exchange service error"

    def __init__(self, detail: Optional[str] = None):
        super().__init__(detail or self.detail)
        self.detail = detail or self.detail


class QuoteNotFoundError(ExchangeError):
    status_code = status.HTTP_404_NOT_FOUND
    detail = "Currency pair not found"


class ProviderUnavailableError(ExchangeError):
    status_code = status.HTTP_502_BAD_GATEWAY
    detail = "Unable to retrieve exchange rates from provider"


class ProviderResponseError(ExchangeError):
    status_code = status.HTTP_502_BAD_GATEWAY
    detail = "Provider response could not be interpreted"


