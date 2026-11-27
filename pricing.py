

def cheapest(prices):
    if not prices:
        return None
    best = prices[0]
    for store in prices:
        if store.price < best.price:
            best = store

    return best

def should_alert(prices, target_price):
    result = cheapest(prices)
    if result is None:
        return False
    return result.price <= target_price

