"""Price sources: one module per seller/API.

Each source implements `PriceSource` from `base.py`. Register new sources in
`ALL_SOURCES` so the scheduled price check picks them up.
"""

from app.sources.base import PriceQuote, PriceSource

ALL_SOURCES: list[PriceSource] = []

__all__ = ["ALL_SOURCES", "PriceQuote", "PriceSource"]
