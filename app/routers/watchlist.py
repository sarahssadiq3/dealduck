from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import WatchlistItem
from app.schemas import AlertOut, WatchlistIn, WatchlistOut
from app.services.alerts import Notifier, check_watchlist, get_notifier
from app.services.price_check import refresh_prices
from app.services.product_lookup import ProductLookup, ProductLookupError, get_product_lookup
from app.services.products import get_or_fetch_product
from app.sources import ALL_SOURCES

router = APIRouter(tags=["watchlist"])

Db = Annotated[Session, Depends(get_db)]


@router.post("/watchlist", response_model=WatchlistOut, status_code=status.HTTP_201_CREATED)
def add_watch(
    body: WatchlistIn, db: Db, lookup: Annotated[ProductLookup, Depends(get_product_lookup)]
):
    """Get alerted when this product's best price is at or below `target_price`."""
    try:
        product = get_or_fetch_product(db, lookup, body.barcode)
    except ProductLookupError as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, "Product lookup failed") from exc
    if product is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No product found for {body.barcode}")

    item = WatchlistItem(product_id=product.id, email=body.email, target_price=body.target_price)
    db.add(item)
    db.commit()
    return item


@router.get("/watchlist", response_model=list[WatchlistOut])
def list_watches(db: Db):
    return list(db.scalars(select(WatchlistItem).order_by(WatchlistItem.created_at.desc())))


@router.delete("/watchlist/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_watch(item_id: int, db: Db):
    item = db.get(WatchlistItem, item_id)
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Watchlist item not found")
    db.delete(item)
    db.commit()


@router.post("/jobs/check-prices", response_model=list[AlertOut])
def run_price_check(db: Db, notifier: Annotated[Notifier, Depends(get_notifier)]):
    """Refresh prices from all sources, then send any alerts.

    Trigger manually for now; later, run on a schedule (APScheduler or AWS EventBridge).
    """
    refresh_prices(db, ALL_SOURCES)
    return check_watchlist(db, notifier)
