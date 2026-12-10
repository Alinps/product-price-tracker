
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

from product_price_tracker.database.price_history_repository import (
    PriceHistoryRepository,
)


@dataclass(frozen=True)
class PriceAnalysis:
    """Represent statistical analysis of a product's price history."""

    product_id: int
    currency: str
    first_price: Decimal
    latest_price: Decimal
    minimum_price: Decimal
    maximum_price: Decimal
    average_price: Decimal
    price_change: Decimal
    percentage_change: Decimal | None
    observation_count: int


class PriceAnalyticsService:
    """Calculate analytical statistics from product price history."""

    def __init__(
        self,
        price_history_repository: PriceHistoryRepository,
    ) -> None:
        self.price_history_repository = price_history_repository

    def analyze_product(
        self,
        product_id: int,
    ) -> PriceAnalysis | None:
        """
        Calculate price statistics for a product.

        Returns:
            PriceAnalysis if observations exist, otherwise None.

        Raises:
            ValueError: If historical records contain multiple currencies.
        """
        history = (
            self.price_history_repository.get_price_history(product_id)
        )

        if not history:
            return None

        currencies = {
            record["currency"]
            for record in history
        }

        if len(currencies) != 1:
            raise ValueError(
                "Cannot analyze price history with different currencies."
            )

        prices = [
            Decimal(record["price_amount"])
            for record in history
        ]

        first_price = prices[0]
        latest_price = prices[-1]

        minimum_price = min(prices)
        maximum_price = max(prices)

        average_price = (
            sum(prices, Decimal("0")) / len(prices)
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        price_change = latest_price - first_price

        if first_price == 0:
            percentage_change = None
        else:
            percentage_change = (
                (price_change / first_price) * Decimal("100")
            ).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP,
            )

        return PriceAnalysis(
            product_id=product_id,
            currency=currencies.pop(),
            first_price=first_price,
            latest_price=latest_price,
            minimum_price=minimum_price,
            maximum_price=maximum_price,
            average_price=average_price,
            price_change=price_change,
            percentage_change=percentage_change,
            observation_count=len(prices),
        )
