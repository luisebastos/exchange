from __future__ import annotations

from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse

from app.clients.awesomeapi import AwesomeAPIClient
from app.config import settings
from app.dependencies import get_account_id
from app.exceptions import ExchangeError
from app.models import ExchangeResponse


app = FastAPI(
    title="Exchange Service",
    version="1.0.0",
    description="Currency conversion microservice backed by AwesomeAPI.",
)

_client = AwesomeAPIClient(settings=settings)


def get_exchange_client() -> AwesomeAPIClient:
    return _client


@app.exception_handler(ExchangeError)
async def exchange_error_handler(_: FastAPI, exc: ExchangeError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.get("/health-check")
async def health_check():
    return {
        "service": settings.service_name,
        "provider": settings.provider_base_url,
    }


@app.get(
    "/exchange/{from_currency}/{to_currency}",
    response_model=ExchangeResponse,
    response_model_by_alias=True,
)
async def get_exchange_rate(
    from_currency: str,
    to_currency: str,
    id_account: str = Depends(get_account_id),
    exchange_client: AwesomeAPIClient = Depends(get_exchange_client),
):
    quote = await exchange_client.fetch_quote(from_currency, to_currency)
    response = ExchangeResponse(
        sell=round(quote.sell, 6),
        buy=round(quote.buy, 6),
        date=quote.date.strftime("%Y-%m-%d %H:%M:%S"),
        id_account=id_account,
    )
    return response


