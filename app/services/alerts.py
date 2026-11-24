"""Compare watchlist targets against the latest prices and send alerts."""

import logging
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import WatchlistItem, utcnow
from app.schemas import AlertOut
from app.services.products import latest_prices

log = logging.getLogger(__name__)


class Notifier(Protocol):
    def send(self, alert: AlertOut) -> None: ...


class LogNotifier:
    """Placeholder that just logs. Swap for an email (SES) or push (FCM) notifier."""

    def send(self, alert: AlertOut) -> None:
        log.info(
            "ALERT to %s: %s is $%s at %s (target $%s)",
            alert.email,
            alert.product_name,
            alert.best_price,
            alert.seller,
            alert.target_price,
        )


def check_watchlist(db: Session, notifier: Notifier) -> list[AlertOut]:
    """Send an alert for each watch whose best current price is at or below target.

    A watch is only re-alerted if the price drops further than the last alert,
    so a scheduled daily run doesn't spam the same deal.
    """
    sent: list[AlertOut] = []
    for item in db.scalars(select(WatchlistItem)):
        prices = latest_prices(db, item.product_id)
        if not prices:
            continue

        best = prices[0]
        if best.price > item.target_price:
            continue
        if item.last_alerted_price is not None and best.price >= item.last_alerted_price:
            continue

        alert = AlertOut(
            watchlist_id=item.id,
            email=item.email,
            product_name=item.product.name,
            target_price=item.target_price,
            best_price=best.price,
            seller=best.seller,
        )
        notifier.send(alert)
        item.last_alerted_price = best.price
        item.last_alerted_at = utcnow()
        sent.append(alert)

    db.commit()
    return sent


def get_notifier() -> Notifier:
    return LogNotifier()
