
from decimal import Decimal

import pytest

from product_price_tracker.database.db_connection import create_connection
from product_price_tracker.database.db_schema import initialize_database
from product_price_tracker.database.product_repository import ProductRepository
from product_price_tracker.database.price_history_repository import (
    PriceHistoryRepository,
)
from product_price_tracker.services.price_analytics_service import (
    PriceAnalyticsService,
)
from product_price_tracker.services.reporting_service import (
    ReportingService,
)


@pytest.fixture
def db_connection():
    """Create an initialized in-memory database."""
    connection = create_connection(":memory:")
    initialize_database(connection)

    yield connection

    connection.close()


@pytest.fixture
def product_repository(db_connection):
    """Create a product repository."""
    return ProductRepository(db_connection)


@pytest.fixture
def price_repository(db_connection):
    """Create a price history repository."""
    return PriceHistoryRepository(db_connection)


@pytest.fixture
def analytics_service(price_repository, product_repository):
    """Create the price analytics service."""
    return PriceAnalyticsService(
        price_history_repository=price_repository,
        product_repository=product_repository,
    )


@pytest.fixture
def reporting_service():
    """Create the reporting service."""
    return ReportingService()


def create_product(product_repository, name):
    """Register a product in the database."""
    slug = name.lower().replace(" ", "-")

    return product_repository.add_product(
        product_url=f"https://books.toscrape.com/{slug}.html",
        product_name=name,
    )


def add_price_observation(
    price_repository,
    product_id,
    price,
    currency="GBP",
):
    """Insert a price observation into the database."""
    return price_repository.add_price_record(
        product_id=product_id,
        price_amount=Decimal(price),
        currency=currency,
    )


def test_generate_individual_product_report(
    product_repository,
    price_repository,
    analytics_service,
    reporting_service,
):
    """Test the complete individual product reporting workflow."""

    product_id = create_product(
        product_repository,
        "Product A",
    )

    add_price_observation(price_repository, product_id, "100.00")
    add_price_observation(price_repository, product_id, "80.00")
    add_price_observation(price_repository, product_id, "75.00")

    analysis = analytics_service.analyze_product(product_id)

    report = reporting_service.generate_product_report(analysis)

    assert analysis is not None
    assert "PRODUCT PRICE REPORT" in report
    assert f"Product ID:          {product_id}" in report
    assert "£100.00" in report
    assert "£75.00" in report
    assert "-25.00%" in report
    assert "Observations:        3" in report


def test_generate_price_reduction_report(
    product_repository,
    price_repository,
    analytics_service,
    reporting_service,
):
    """Test the complete multiple-product reporting workflow."""

    product_a = create_product(product_repository, "Product A")
    product_b = create_product(product_repository, "Product B")
    product_c = create_product(product_repository, "Product C")

    # Product A: £100 -> £70 (reduction of £30)
    add_price_observation(price_repository, product_a, "100.00")
    add_price_observation(price_repository, product_a, "70.00")

    # Product B: £80 -> £65 (reduction of £15)
    add_price_observation(price_repository, product_b, "80.00")
    add_price_observation(price_repository, product_b, "65.00")

    # Product C: £50 -> £60 (price increase)
    add_price_observation(price_repository, product_c, "50.00")
    add_price_observation(price_repository, product_c, "60.00")

    analyses = analytics_service.get_price_reductions()

    report = reporting_service.generate_price_reduction_report(
        analyses
    )

    assert len(analyses) == 2

    assert analyses[0].product_id == product_a
    assert analyses[1].product_id == product_b

    assert "PRODUCT PRICE REDUCTION REPORT" in report
    assert "£30.00" in report
    assert "£15.00" in report
    assert "Total Products with Price Reductions: 2" in report

    assert f"Product ID: {product_a}" in report
    assert f"Product ID: {product_b}" in report
    assert f"Product ID: {product_c}" not in report


def test_generate_report_for_product_without_price_history(
    product_repository,
    analytics_service,
    reporting_service,
):
    """Test reporting when a product has no price observations."""

    product_id = create_product(
        product_repository,
        "Product Without History",
    )

    analysis = analytics_service.analyze_product(product_id)

    report = reporting_service.generate_product_report(analysis)

    assert analysis is None
    assert "No price history available" in report


def test_generate_report_when_no_products_have_price_reductions(
    product_repository,
    price_repository,
    analytics_service,
    reporting_service,
):
    """Test reporting when no products have reduced prices."""

    product_a = create_product(product_repository, "Product A")
    product_b = create_product(product_repository, "Product B")

    # Product A: unchanged price
    add_price_observation(price_repository, product_a, "50.00")
    add_price_observation(price_repository, product_a, "50.00")

    # Product B: increased price
    add_price_observation(price_repository, product_b, "60.00")
    add_price_observation(price_repository, product_b, "80.00")

    analyses = analytics_service.get_price_reductions()

    report = reporting_service.generate_price_reduction_report(
        analyses
    )

    assert analyses == []
    assert "No products with price reductions found." in report
    assert "Total Products with Price Reductions: 0" in report
