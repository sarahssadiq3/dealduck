from decimal import Decimal

from models import Price
from pricing import cheapest, should_alert


def test_cheapest_picks_lowest_price():
    prices = [Price("Kroger", Decimal("4.99")), Price("Target", Decimal("3.79"))]
    assert cheapest(prices) == Price("Target", Decimal("3.79"))


def test_cheapest_empty_list_none():
    assert cheapest([]) is None


def test_should_alert_when_price_equals_target():
    prices = [Price("Kroger", Decimal("4.99")), Price("Target", Decimal("3.79"))]
    assert should_alert(prices, Decimal("3.79"))


def test_should_alert_price_above_target():
    prices = [Price("Kroger", Decimal("4.99")), Price("Target", Decimal("3.79"))]
    assert not should_alert(prices, Decimal("3.69")) 



def test_should_alert_empty_list():
    assert not should_alert([], Decimal("3.69"))
