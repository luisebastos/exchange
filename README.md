# Exchange Service

Python FastAPI microservice responsible for converting values between currencies by consuming the AwesomeAPI public FX endpoint.

## Running locally

```bash
cd exchange
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

### Environment variables

| variable | default | description |
|----------|---------|-------------|
| `EXCHANGE_PROVIDER_BASE_URL` | `https://economia.awesomeapi.com.br/json/last` | Base URL used to fetch quotes |
| `EXCHANGE_HTTP_TIMEOUT_SECONDS` | `5.0` | Timeout applied to outbound HTTP requests |
| `EXCHANGE_HTTP_MAX_RETRIES` | `2` | Number of retries in case of transient failures |

### Authentication

Requests must include the `Authorization: Bearer <token>` header when routed through the gateway. The gateway will forward the resolved account identifier inside the `id-account` header, which is required by this service. Requests lacking this header are rejected with HTTP 401.

### Example

```
GET /exchange/USD/EUR
id-account: 0195ae95-5be7-7dd3-b35d-7a7d87c404fb

{
  "sell": 0.82,
  "buy": 0.80,
  "date": "2025-11-14 10:30:00",
  "id-account": "0195ae95-5be7-7dd3-b35d-7a7d87c404fb"
}
```



