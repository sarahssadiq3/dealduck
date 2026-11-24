from tests.conftest import DORITOS

BARCODE = DORITOS.barcode


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_lookup_product_and_cache_it(client, lookup):
    first = client.get(f"/products/{BARCODE}")
    assert first.status_code == 200
    assert first.json()["name"] == "Doritos Nacho Cheese"

    client.get(f"/products/{BARCODE}")
    assert lookup.calls == 1  # second request served from our database


def test_unknown_barcode_returns_404(client):
    assert client.get("/products/12345678").status_code == 404


def test_invalid_barcode_returns_422(client):
    assert client.get("/products/not-a-barcode").status_code == 422


def test_prices_are_latest_per_seller_cheapest_first(client):
    client.post(f"/products/{BARCODE}/prices", json={"seller": "Kroger", "price": "4.99"})
    client.post(f"/products/{BARCODE}/prices", json={"seller": "Walmart", "price": "4.48"})
    # Kroger's price drops; only the newer Kroger price should be shown.
    client.post(f"/products/{BARCODE}/prices", json={"seller": "Kroger", "price": "3.99"})

    prices = client.get(f"/products/{BARCODE}/prices").json()
    assert [(p["seller"], p["price"]) for p in prices] == [("Kroger", "3.99"), ("Walmart", "4.48")]


def test_alert_fires_once_when_price_drops_below_target(client, notifier):
    resp = client.post(
        "/watchlist",
        json={"barcode": BARCODE, "email": "test@example.com", "target_price": "4.00"},
    )
    assert resp.status_code == 201

    client.post(f"/products/{BARCODE}/prices", json={"seller": "Walmart", "price": "4.48"})
    assert client.post("/jobs/check-prices").json() == []  # above target: no alert

    client.post(f"/products/{BARCODE}/prices", json={"seller": "Target", "price": "3.79"})
    alerts = client.post("/jobs/check-prices").json()
    assert len(alerts) == 1
    assert alerts[0]["seller"] == "Target"
    assert alerts[0]["best_price"] == "3.79"

    # Same price on the next run: don't re-send.
    assert client.post("/jobs/check-prices").json() == []
    assert len(notifier.sent) == 1


def test_delete_watch(client):
    item = client.post(
        "/watchlist",
        json={"barcode": BARCODE, "email": "test@example.com", "target_price": "4.00"},
    ).json()
    assert client.delete(f"/watchlist/{item['id']}").status_code == 204
    assert client.get("/watchlist").json() == []
