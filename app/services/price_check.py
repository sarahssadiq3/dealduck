"""Fetch fresh prices for every watched product from every registered source."""

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import PriceObservation, Product, WatchlistItem
from app.sources import PriceSource

log = logging.getLogger(__name__)


def refresh_prices(db: Session, sources: list[PriceSource]) -> int:
    """Record a new PriceObservation for each quote. Returns how many were saved."""
    watched = db.scalars(select(Product).where(Product.id.in_(select(WatchlistItem.product_id))))
    saved = 0
    for product in watched:
        for source in sources:
            try:
                quotes = source.get_prices(product.barcode)
            except Exception:
                # One broken source shouldn't stop the others.
                log.exception("Price source %s failed for %s", source.name, product.barcode)
                continue
            for q in quotes:
                db.add(
                    PriceObservation(
                        product_id=product.id,
                        source=source.name,
                        seller=q.seller,
                        price=q.price,
                        currency=q.currency,
                        url=q.url,
                    )
                )
                saved += 1
    db.commit()
    return saved
