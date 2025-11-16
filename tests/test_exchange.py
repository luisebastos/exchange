from datetime import datetime

from fastapi.testclient import TestClient

from app.main import app, get_exchange_client
from app.models import ExchangeQuote


class _FakeClient:
    async def fetch_quote(self, from_currency: str, to_currency: str) -> ExchangeQuote:
        assert from_currency == "USD"
        assert to_currency == "EUR"
        return ExchangeQuote(
            sell=1.123456,
            buy=1.113456,
            date=datetime(2025, 11, 14, 10, 30, 0),
        )


client = TestClient(app)


def setup_function(_):
    app.dependency_overrides[get_exchange_client] = lambda: _FakeClient()


def teardown_function(_):
    app.dependency_overrides.clear()


def test_requires_account_header():
    response = client.get("/exchange/USD/EUR")
    assert response.status_code == 401


def test_returns_quote_payload():
    response = client.get(
        "/exchange/USD/EUR",
        headers={"id-account": "123e4567-e89b-12d3-a456-426614174000"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["sell"] == 1.123456
    assert body["buy"] == 1.113456
    assert body["date"] == "2025-11-14 10:30:00"
    assert body["id-account"] == "123e4567-e89b-12d3-a456-426614174000"

