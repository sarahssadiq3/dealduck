import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.services.alerts import get_notifier
from app.services.product_lookup import ProductInfo, get_product_lookup

DORITOS = ProductInfo(
    barcode="0028400090858",
    name="Doritos Nacho Cheese",
    brand="Doritos",
    quantity="9.25 oz",
    image_url=None,
)


class FakeLookup:
    def __init__(self, products: dict[str, ProductInfo]):
        self.products = products
        self.calls = 0

    def lookup(self, barcode: str) -> ProductInfo | None:
        self.calls += 1
        return self.products.get(barcode)


class RecordingNotifier:
    def __init__(self):
        self.sent = []

    def send(self, alert):
        self.sent.append(alert)


@pytest.fixture
def db_session():
    # Fresh in-memory database for every test.
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, expire_on_commit=False)()
    yield session
    session.close()


@pytest.fixture
def lookup():
    return FakeLookup({DORITOS.barcode: DORITOS})


@pytest.fixture
def notifier():
    return RecordingNotifier()


@pytest.fixture
def client(db_session, lookup, notifier):
    app.dependency_overrides[get_db] = lambda: db_session
    app.dependency_overrides[get_product_lookup] = lambda: lookup
    app.dependency_overrides[get_notifier] = lambda: notifier
    # Not using `with TestClient(...)` so the app's startup doesn't touch the real DB file.
    yield TestClient(app)
    app.dependency_overrides.clear()
