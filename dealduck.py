from decimal import Decimal

import requests

from lookup import lookup_product
from models import Price
from pricing import cheapest, should_alert


def main():
    try:
        product = lookup_product("0028400090858") 
    
    except requests.RequestException:
        print("Couldn't reach Open Food Facts. Check your connection")
        return

    if product is None:
            print("No product found for that barcode")
            return


    prices =[ Price("Walmart", Decimal('4.48')),
            Price("Kroger", Decimal('4.99')), 
            Price("Target", Decimal('3.79'))]


    cheapest_check = cheapest(prices)
    print(f"Cheapest {product.brand} {product.name}: ${cheapest_check.price} at {cheapest_check.seller}")
    print(f"Alert? {should_alert(prices, Decimal('4.00'))}")

    print(cheapest([]))                 # should print: None
    print(should_alert([], Decimal('4.00')))       # should print: False

    print(prices)

if __name__ == "__main__":
    main()