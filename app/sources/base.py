from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol


@dataclass(frozen=True)
class PriceQuote:
    seller: str
    price: Decimal
    currency: str = "USD"
    url: str | None = None


class PriceSource(Protocol):
    """A seller or price API. Example implementations to add: Kroger, Walmart, Best Buy.

    Only use official APIs or data you're permitted to access. Scraping usually
    violates retailers' terms of service.
    """

    name: str  # short id stored on each PriceObservation, e.g. "kroger"

    def get_prices(self, barcode: str) -> list[PriceQuote]:
        """Return current prices for this barcode (empty list if not carried)."""
        ...
