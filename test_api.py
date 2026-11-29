from fastapi.testclient import TestClient
import requests

import api
import lookup
from models import Product

client = TestClient(api.app)


def test_get_product_found(monkeypatch):
    def fake_lookup(barcode):
        return Product(barcode, "Test Chips", "TestBrand")

    monkeypatch.setattr(api, "lookup_product", fake_lookup) 

    response = client.get("/products/12345678")
    assert response.status_code == 200
    assert response.json() == {"barcode": "12345678", "name": "Test Chips", "brand": "TestBrand"}
    
def test_get_product_offline(monkeypatch):
    def fake_lookup(barcode):
        raise requests.ConnectionError()

    monkeypatch.setattr(api, "lookup_product", fake_lookup) 

    response = client.get("/products/000000")
    assert response.status_code == 502
    assert response.json() == {"detail": "Couldn't reach Open Food Facts"}

def test_get_product_not_found(monkeypatch):
    def fake_lookup(barcode):
        return None

    monkeypatch.setattr(api, "lookup_product", fake_lookup)   

    barcode="000000"
    response = client.get(f"/products/{barcode}")
    assert response.status_code == 404
    assert response.json() == {"detail": f"No product found for barcode {barcode}"}
    

def test_health(monkeypatch):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "UP"}