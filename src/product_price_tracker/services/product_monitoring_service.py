
from dataclasses import dataclass
from decimal import Decimal

from product_price_tracker.database.product_repository import (
    ProductRepository,
)
from product_price_tracker.services.price_comparison import (
    PriceComparison,
)
from product_price_tracker.services.price_tracking_service import (
    PriceTrackingService,
)
from product_price_tracker.services.scraper import scrape_product
from product_price_tracker.utils.price_parser import parse_price


@dataclass(frozen=True)
class ProductTrackingResult:
    """Represent the result of tracking a product."""

    product_id: int
    product_name: str
    product_url: str
    current_price: Decimal
    currency: str
    availability: str | None
    comparison: PriceComparison


class ProductMonitoringService:
    """Coordinate scraping, product registration and price tracking."""

    def __init__(
        self,
        product_repository: ProductRepository,
        price_tracking_service: PriceTrackingService,
    ) -> None:
        self.product_repository = product_repository
        self.price_tracking_service = price_tracking_service

    def track_product(self, product_url: str) -> ProductTrackingResult:
        """Scrape a product and save its latest price observation."""

        product_data = scrape_product(product_url)

        product_name = product_data["product_name"]
        price_text = product_data["price"]
        availability = product_data["availability"]

        if not product_name:
            raise ValueError("Product name is missing.")

        if not price_text:
            raise ValueError("Product price is missing.")

        current_price, currency = parse_price(price_text)

        product_id = self.product_repository.add_product(
            product_url=product_url,
            product_name=product_name,
        )

        comparison = self.price_tracking_service.track_price(
            product_id=product_id,
            current_price=current_price,
            currency=currency,
            availability=availability,
        )

        return ProductTrackingResult(
            product_id=product_id,
            product_name=product_name,
            product_url=product_url,
            current_price=current_price,
            currency=currency,
            availability=availability,
            comparison=comparison,
        )
