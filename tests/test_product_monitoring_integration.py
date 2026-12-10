
from decimal import Decimal

import pytest

from product_price_tracker.database.db_connection import create_connection
from product_price_tracker.database.db_schema import initialize_database
from product_price_tracker.database.product_repository import ProductRepository
from product_price_tracker.database.price_history_repository import (
    PriceHistoryRepository,
)
from product_price_tracker.services.price_tracking_service import (
    PriceTrackingService,
)
from product_price_tracker.services.product_monitoring_service import (
    ProductMonitoringService,
)
from product_price_tracker.services.scraper import ProductExtractionError


PRODUCT_URL = (
    "https://books.toscrape.com/catalogue/"
    "a-light-in-the-attic_1000/index.html"
)


@pytest.fixture
def db_connection(tmp_path):
    """Create a temporary SQLite database for integration tests."""
    db_path = tmp_path / "integration_test.db"

    connection = create_connection(db_path)
    initialize_database(connection)

    yield connection

    connection.close()


@pytest.fixture
def repositories(db_connection):
    """Create the real database repositories."""
    return {
        "products": ProductRepository(db_connection),
        "prices": PriceHistoryRepository(db_connection),
    }


@pytest.fixture
def monitoring_service(repositories):
    """Create the complete product monitoring service."""
    price_tracking_service = PriceTrackingService(
        repositories["prices"]
    )

    return ProductMonitoringService(
        product_repository=repositories["products"],
        price_tracking_service=price_tracking_service,
    )


def create_product_html(
    price: str,
    product_name: str = "A Light in the Attic",
) -> str:
    """Generate HTML matching the Books to Scrape structure."""
    return f"""
    <html>
        <body>
            <div class="product_main">
                <h1>{product_name}</h1>
                <p class="price_color">{price}</p>
                <p class="instock availability">
                    In stock (22 available)
                </p>
            </div>
        </body>
    </html>
    """


def test_complete_first_observation_workflow(
    monitoring_service,
    repositories,
    monkeypatch,
):
    """Test scraping, parsing, registration and first price storage."""

    html = create_product_html("£51.77")

    monkeypatch.setattr(
        "product_price_tracker.services.scraper.fetch_webpage",
        lambda url: html,
    )

    result = monitoring_service.track_product(PRODUCT_URL)

    assert result.product_name == "A Light in the Attic"
    assert result.product_url == PRODUCT_URL
    assert result.current_price == Decimal("51.77")
    assert result.currency == "GBP"
    assert result.comparison.status == "first_observation"

    product = repositories["products"].get_product_by_url(
        PRODUCT_URL
    )

    assert product is not None
    assert product["id"] == result.product_id

    history = repositories["prices"].get_price_history(
        result.product_id
    )

    assert len(history) == 1
    assert history[0]["price_amount"] == "51.77"
    assert history[0]["currency"] == "GBP"


def test_price_decrease_across_multiple_observations(
    monitoring_service,
    repositories,
    monkeypatch,
):
    """Test that subsequent observations detect a price decrease."""

    html_pages = [
        create_product_html("£51.77"),
        create_product_html("£49.99"),
    ]

    def fake_fetch_webpage(url):
        return html_pages.pop(0)

    monkeypatch.setattr(
        "product_price_tracker.services.scraper.fetch_webpage",
        fake_fetch_webpage,
    )

    first_result = monitoring_service.track_product(PRODUCT_URL)
    second_result = monitoring_service.track_product(PRODUCT_URL)

    assert first_result.comparison.status == "first_observation"

    assert second_result.comparison.status == "decreased"
    assert second_result.comparison.previous_price == Decimal("51.77")
    assert second_result.comparison.current_price == Decimal("49.99")
    assert second_result.comparison.difference == Decimal("-1.78")

    # The same URL should reuse the existing product record.
    assert first_result.product_id == second_result.product_id

    products = repositories["products"].get_all_products()

    assert len(products) == 1

    history = repositories["prices"].get_price_history(
        second_result.product_id
    )

    assert len(history) == 2
    assert history[0]["price_amount"] == "51.77"
    assert history[1]["price_amount"] == "49.99"


def test_scraping_failure_does_not_create_product(
    monitoring_service,
    repositories,
    monkeypatch,
):
    """Ensure invalid product HTML does not create database records."""

    invalid_html = """
    <html>
        <body>
            <h1>A Light in the Attic</h1>
        </body>
    </html>
    """

    monkeypatch.setattr(
        "product_price_tracker.services.scraper.fetch_webpage",
        lambda url: invalid_html,
    )

    with pytest.raises(ProductExtractionError):
        monitoring_service.track_product(PRODUCT_URL)

    products = repositories["products"].get_all_products()

    assert products == []
