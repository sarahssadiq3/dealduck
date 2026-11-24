# PriceWatch

Scan a product's barcode, compare its price across sellers, and get alerted when it drops below a price you choose.

> **Status:** early development. The API, data model, barcode lookup, and alert logic work; real retailer price sources are next.

## How it works

```
 scan barcode ──► GET /products/{barcode} ──► Open Food Facts (name, brand, image)
                                                  │ cached in DB
 price sources ──► PriceObservation rows ◄────────┘   (every check appends → price history)
 (Kroger, …)              │
                          ▼
 POST /jobs/check-prices ──► compare best price vs. each WatchlistItem.target_price ──► alert
```

- **Products** are looked up by barcode once, then cached.
- **Price observations** are append-only, so the same table powers "cheapest right now" and price-history charts.
- **Price sources** are plug-ins (`app/sources/`). Each implements `get_prices(barcode)`; one failing source doesn't break the others.
- **Alerts** fire when the best current price is at or below the target, and only re-fire if the price drops further, so a daily job doesn't spam.

## Tech

FastAPI · SQLAlchemy 2 · Pydantic · httpx · SQLite (dev) / PostgreSQL (prod) · pytest · Ruff · GitHub Actions · [uv](https://docs.astral.sh/uv/)

## Running locally

Requires [uv](https://docs.astral.sh/uv/getting-started/installation/) (it installs the right Python automatically).

```sh
uv sync                                  # install dependencies
uv run uvicorn app.main:app --reload     # start the API on http://localhost:8000
```

Open **http://localhost:8000/docs** for interactive API docs. Try it:

```sh
curl localhost:8000/products/0028400090858                       # look up a product
curl -X POST localhost:8000/products/0028400090858/prices \
     -H 'content-type: application/json' -d '{"seller":"Kroger","price":"1.29"}'
curl -X POST localhost:8000/watchlist \
     -H 'content-type: application/json' \
     -d '{"barcode":"0028400090858","email":"you@example.com","target_price":"1.50"}'
curl -X POST localhost:8000/jobs/check-prices                    # alert is logged to the console
```

## Tests and linting

```sh
uv run pytest
uv run ruff check . && uv run ruff format --check .
```

Tests use an in-memory database and fake external services, so they run offline in well under a second. CI runs the same checks on every push.

## API

| Method | Path | Description |
|---|---|---|
| GET | `/products/{barcode}` | Product details (fetched from Open Food Facts on first lookup) |
| GET | `/products/{barcode}/prices` | Latest price at each seller, cheapest first |
| POST | `/products/{barcode}/prices` | Record a price manually |
| POST | `/watchlist` | Watch a product with a target price |
| GET | `/watchlist` | List watches |
| DELETE | `/watchlist/{id}` | Remove a watch |
| POST | `/jobs/check-prices` | Refresh prices from all sources and send alerts |
| GET | `/health` | Health check |

## Project layout

```
app/
├── main.py              # FastAPI app
├── config.py            # settings from env / .env
├── db.py                # engine + session
├── models.py            # Product, PriceObservation, WatchlistItem
├── schemas.py           # request/response models
├── routers/             # HTTP endpoints
├── services/            # product lookup, price refresh, alerts
└── sources/             # price-source plug-ins (add retailers here)
tests/
```

## Roadmap

- [ ] First real price source (Kroger Products API)
- [ ] Scheduled price checks (APScheduler, or AWS EventBridge + Lambda)
- [ ] Email alerts via Amazon SES
- [ ] Alembic migrations + PostgreSQL
- [ ] User accounts and auth
- [ ] Web front end with camera barcode scanning
- [ ] Price-history chart
- [ ] Deploy to AWS with Terraform

## Data sources

Product data from [Open Food Facts](https://world.openfoodfacts.org), available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). Prices come only from official retailer APIs or data the project is permitted to use.
