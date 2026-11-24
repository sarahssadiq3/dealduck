"""Barcode -> product details, via the free Open Food Facts database."""

from dataclasses import dataclass
from typing import Protocol

import httpx

from app.config import get_settings


@dataclass(frozen=True)
class ProductInfo:
    barcode: str
    name: str
    brand: str | None = None
    quantity: str | None = None
    image_url: str | None = None


class ProductLookup(Protocol):
    def lookup(self, barcode: str) -> ProductInfo | None: ...


class ProductLookupError(Exception):
    """The upstream lookup service failed (network error, 5xx, bad response)."""


class OpenFoodFactsLookup:
    """Docs: https://openfoodfacts.github.io/openfoodfacts-server/api/"""

    FIELDS = "code,product_name,brands,quantity,image_front_url"

    def __init__(self, client: httpx.Client):
        self._client = client

    def lookup(self, barcode: str) -> ProductInfo | None:
        try:
            resp = self._client.get(
                f"/api/v2/product/{barcode}.json", params={"fields": self.FIELDS}
            )
        except httpx.HTTPError as exc:
            raise ProductLookupError(str(exc)) from exc

        if resp.status_code == 404:
            return None
        if resp.status_code >= 400:
            raise ProductLookupError(f"Open Food Facts returned HTTP {resp.status_code}")

        data = resp.json()
        product = data.get("product")
        if data.get("status") != 1 or not product:
            return None

        brands = product.get("brands") or ""
        return ProductInfo(
            barcode=barcode,
            name=product.get("product_name") or "Unknown product",
            # "brands" is a comma-separated list; the first one is the main brand.
            brand=brands.split(",")[0].strip() or None,
            quantity=product.get("quantity") or None,
            image_url=product.get("image_front_url") or None,
        )


def get_product_lookup() -> ProductLookup:
    """FastAPI dependency. Override this in tests to avoid real network calls."""
    settings = get_settings()
    client = httpx.Client(
        base_url=settings.open_food_facts_base_url,
        headers={"User-Agent": settings.user_agent},
        timeout=settings.http_timeout_seconds,
    )
    return OpenFoodFactsLookup(client)
