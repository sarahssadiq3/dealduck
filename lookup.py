import requests

from models import Product

def lookup_product(barcode):
    url = f"https://world.openfoodfacts.org/api/v2/product/{barcode}.json"
    r = requests.get(url, headers={"User-Agent": "DealDuck/0.1 (learning project)"}, timeout=10)
    data = r.json()
    
    if data['status'] == 0 :
        return None
    
    info = data['product']

    brand = info.get("brands")

    if brand:
        brand = brand.split(",")[0].strip()
    else:
        brand = None

    name = info.get('product_name') or "Unknown product"

    return Product(barcode, name, brand)