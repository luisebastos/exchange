from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from pydantic import BaseModel, Field


@dataclass
class ExchangeQuote:
    sell: float
    buy: float
    date: datetime


class ExchangeResponse(BaseModel):
    sell: float = Field(..., description="Sell price for the currency pair")
    buy: float = Field(..., description="Buy price for the currency pair")
    date: str = Field(
        ...,
        description="Timestamp provided by the exchange provider "
        "formatted as YYYY-MM-DD HH:MM:SS",
    )
    id_account: str = Field(..., alias="id-account", description="Authenticated account")

    model_config = {"populate_by_name": True}


