from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Price:
    seller: str
    price: Decimal

@dataclass
class Product:
    barcode: str
    name: str
