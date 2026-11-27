from decimal import Decimal

from models import Product
from models import Price
from pricing import cheapest, should_alert


def main():
    product = Product("0028400090858", "Doritos Nacho Cheese")

    prices =[ Price("Walmart", Decimal('4.48')),
            Price("Kroger", Decimal('4.99')), 
            Price("Target", Decimal('3.79'))]


    cheapest_check = cheapest(prices)
    print(f"Cheapest {product.name}: ${cheapest_check.price} at {cheapest_check.seller}")
    print(f"Alert? {should_alert(prices, Decimal('4.00'))}")

    print(cheapest([]))                 # should print: None
    print(should_alert([], Decimal('4.00')))       # should print: False

    print(prices)

if __name__ == "__main__":
    main()