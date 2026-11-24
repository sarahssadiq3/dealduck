from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

Barcode = Annotated[str, StringConstraints(pattern=r"^\d{8,14}$")]
Price = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    barcode: str
    name: str
    brand: str | None
    quantity: str | None
    image_url: str | None


class PriceIn(BaseModel):
    seller: str = Field(min_length=1, max_length=255)
    price: Price
    url: str | None = None


class PriceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    source: str
    seller: str
    price: Decimal
    currency: str
    url: str | None
    observed_at: datetime


class WatchlistIn(BaseModel):
    barcode: Barcode
    email: EmailStr
    target_price: Price


class WatchlistOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product: ProductOut
    email: str
    target_price: Decimal
    last_alerted_price: Decimal | None
    created_at: datetime


class AlertOut(BaseModel):
    watchlist_id: int
    email: str
    product_name: str
    target_price: Decimal
    best_price: Decimal
    seller: str
