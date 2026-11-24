from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import PriceObservation, Product
from app.services.product_lookup import ProductLookup


def get_or_fetch_product(db: Session, lookup: ProductLookup, barcode: str) -> Product | None:
    """Return the product from our DB, fetching and caching it on first sight."""
    product = db.scalar(select(Product).where(Product.barcode == barcode))
    if product:
        return product

    info = lookup.lookup(barcode)
    if info is None:
        return None

    product = Product(
        barcode=info.barcode,
        name=info.name,
        brand=info.brand,
        quantity=info.quantity,
        image_url=info.image_url,
    )
    db.add(product)
    db.commit()
    return product


def latest_prices(db: Session, product_id: int) -> list[PriceObservation]:
    """Most recent price from each seller, cheapest first."""
    latest = (
        select(
            PriceObservation.source,
            PriceObservation.seller,
            func.max(PriceObservation.observed_at).label("observed_at"),
        )
        .where(PriceObservation.product_id == product_id)
        .group_by(PriceObservation.source, PriceObservation.seller)
        .subquery()
    )
    stmt = (
        select(PriceObservation)
        .join(
            latest,
            (PriceObservation.source == latest.c.source)
            & (PriceObservation.seller == latest.c.seller)
            & (PriceObservation.observed_at == latest.c.observed_at),
        )
        .where(PriceObservation.product_id == product_id)
        .order_by(PriceObservation.price, PriceObservation.seller)
    )
    return list(db.scalars(stmt))
