import httpx
import pytest

from app.services.product_lookup import OpenFoodFactsLookup, ProductLookupError


def make_lookup(handler) -> OpenFoodFactsLookup:
    client = httpx.Client(base_url="https://off.test", transport=httpx.MockTransport(handler))
    return OpenFoodFactsLookup(client)


def test_parses_open_food_facts_response():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/v2/product/0028400090858.json"
        return httpx.Response(
            200,
            json={
                "status": 1,
                "product": {
                    "product_name": "Nacho Cheese Tortilla Chips",
                    "brands": "Doritos, Frito-Lay",
                    "quantity": "9.25 oz",
                    "image_front_url": "https://images.example/doritos.jpg",
                },
            },
        )

    info = make_lookup(handler).lookup("0028400090858")
    assert info is not None
    assert info.name == "Nacho Cheese Tortilla Chips"
    assert info.brand == "Doritos"
    assert info.quantity == "9.25 oz"


def test_not_found_returns_none():
    lookup = make_lookup(lambda _req: httpx.Response(404, json={"status": 0}))
    assert lookup.lookup("00000000") is None


def test_status_zero_returns_none():
    lookup = make_lookup(lambda _req: httpx.Response(200, json={"status": 0}))
    assert lookup.lookup("00000000") is None


def test_server_error_raises():
    lookup = make_lookup(lambda _req: httpx.Response(503))
    with pytest.raises(ProductLookupError):
        lookup.lookup("00000000")
