
from decimal import Decimal

from product_price_tracker.database.price_history_repository import (
    PriceHistoryRepository,
)
from product_price_tracker.services.price_comparison import (
    PriceComparison,
    compare_prices,
)


class PriceTrackingService:
    """Coordinate price comparison and price-history storage."""

    def __init__(
        self,
        price_history_repository: PriceHistoryRepository,
    ) -> None:
        self.price_history_repository = price_history_repository

    def track_price(
        self,
        product_id: int,
        current_price: Decimal,
        currency: str,
        availability: str | None = None,
    ) -> PriceComparison:
        """Compare and store a new price observation."""

        latest_record = (
            self.price_history_repository.get_latest_price(product_id)
        )

        previous_price = (
            Decimal(latest_record["price_amount"])
            if latest_record is not None
            else None
        )

        if latest_record is not None:
            previous_currency = latest_record["currency"]

            if previous_currency != currency:
                raise ValueError(
                    "Cannot compare prices with different currencies."
                )

        comparison = compare_prices(
            previous_price=previous_price,
            current_price=current_price,
        )

        self.price_history_repository.add_price_record(
            product_id=product_id,
            price_amount=comparison.current_price,
            currency=currency,
            availability=availability,
        )

        return comparison
