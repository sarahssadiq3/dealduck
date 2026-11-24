from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import PriceObservation, Product
from app.schemas import PriceIn, PriceOut, ProductOut
from app.services.product_lookup import ProductLookup, ProductLookupError, get_product_lookup
from app.services.products import get_or_fetch_product, latest_prices

router = APIRouter(prefix="/products", tags=["products"])

BarcodePath = Annotated[str, Path(pattern=r"^\d{8,14}$", examples=["0028400090858"])]
Db = Annotated[Session, Depends(get_db)]
Lookup = Annotated[ProductLookup, Depends(get_product_lookup)]


def _product_or_404(db: Session, lookup: ProductLookup, barcode: str) -> Product:
    try:
        product = get_or_fetch_product(db, lookup, barcode)
    except ProductLookupError as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, "Product lookup failed") from exc
    if product is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No product found for barcode {barcode}")
    return product


@router.get("/{barcode}", response_model=ProductOut)
def get_product(barcode: BarcodePath, db: Db, lookup: Lookup):
    """Look up a product by barcode (the value a scanner returns)."""
    return _product_or_404(db, lookup, barcode)


@router.get("/{barcode}/prices", response_model=list[PriceOut])
def get_prices(barcode: BarcodePath, db: Db, lookup: Lookup):
    """Latest price at each seller, cheapest first."""
    product = _product_or_404(db, lookup, barcode)
    return latest_prices(db, product.id)


@router.post("/{barcode}/prices", response_model=PriceOut, status_code=status.HTTP_201_CREATED)
def add_price(barcode: BarcodePath, body: PriceIn, db: Db, lookup: Lookup):
    """Record a price by hand. Useful for testing alerts before real sources exist."""
    product = _product_or_404(db, lookup, barcode)
    obs = PriceObservation(
        product_id=product.id, source="manual", seller=body.seller, price=body.price, url=body.url
    )
    db.add(obs)
    db.commit()
    return obs
