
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


@pytest.fixture
def db_connection():
    """Create an initialized in-memory database."""
    connection = create_connection(":memory:")
    initialize_database(connection)

    yield connection

    connection.close()


@pytest.fixture
def product_id(db_connection):
    """Create a test product."""
    repository = ProductRepository(db_connection)

    return repository.add_product(
        product_url="https://books.toscrape.com/test-product.html",
        product_name="Test Product",
    )


@pytest.fixture
def price_repository(db_connection):
    """Create a price history repository."""
    return PriceHistoryRepository(db_connection)


@pytest.fixture
def analytics_service(price_repository):
    """Create the analytics service."""
    return PriceAnalyticsService(price_repository)


def add_price_observation(
    repository,
    product_id,
    price,
    currency="GBP",
):
    """Insert a price observation for testing."""
    return repository.add_price_record(
        product_id=product_id,
        price_amount=Decimal(price),
        currency=currency,
    )


def test_analyze_product_without_history(
    analytics_service,
    product_id,
):
    result = analytics_service.analyze_product(product_id)

    assert result is None


def test_analyze_product_with_single_observation(
    analytics_service,
    price_repository,
    product_id,
):
    add_price_observation(
        price_repository,
        product_id,
        "51.77",
    )

    result = analytics_service.analyze_product(product_id)

    assert result is not None
    assert result.first_price == Decimal("51.77")
    assert result.latest_price == Decimal("51.77")
    assert result.minimum_price == Decimal("51.77")
    assert result.maximum_price == Decimal("51.77")
    assert result.average_price == Decimal("51.77")
    assert result.price_change == Decimal("0.00")
    assert result.percentage_change == Decimal("0.00")
    assert result.observation_count == 1


def test_analyze_multiple_price_observations(
    analytics_service,
    price_repository,
    product_id,
):
    add_price_observation(price_repository, product_id, "60.00")
    add_price_observation(price_repository, product_id, "65.00")
    add_price_observation(price_repository, product_id, "45.00")

    result = analytics_service.analyze_product(product_id)

    assert result is not None
    assert result.first_price == Decimal("60.00")
    assert result.latest_price == Decimal("45.00")
    assert result.minimum_price == Decimal("45.00")
    assert result.maximum_price == Decimal("65.00")
    assert result.average_price == Decimal("56.67")
    assert result.price_change == Decimal("-15.00")
    assert result.percentage_change == Decimal("-25.00")
    assert result.observation_count == 3
    assert result.currency == "GBP"


def test_analyze_price_increase(
    analytics_service,
    price_repository,
    product_id,
):
    add_price_observation(price_repository, product_id, "40.00")
    add_price_observation(price_repository, product_id, "50.00")

    result = analytics_service.analyze_product(product_id)

    assert result is not None
    assert result.price_change == Decimal("10.00")
    assert result.percentage_change == Decimal("25.00")


def test_analyze_unchanged_price(
    analytics_service,
    price_repository,
    product_id,
):
    add_price_observation(price_repository, product_id, "50.00")
    add_price_observation(price_repository, product_id, "50.00")

    result = analytics_service.analyze_product(product_id)

    assert result is not None
    assert result.price_change == Decimal("0.00")
    assert result.percentage_change == Decimal("0.00")


def test_percentage_change_when_first_price_is_zero(
    analytics_service,
    price_repository,
    product_id,
):
    add_price_observation(price_repository, product_id, "0.00")
    add_price_observation(price_repository, product_id, "20.00")

    result = analytics_service.analyze_product(product_id)

    assert result is not None
    assert result.price_change == Decimal("20.00")
    assert result.percentage_change is None


def test_different_currencies_raise_error(
    analytics_service,
    price_repository,
    product_id,
):
    add_price_observation(
        price_repository,
        product_id,
        "50.00",
        "GBP",
    )

    add_price_observation(
        price_repository,
        product_id,
        "60.00",
        "USD",
    )

    with pytest.raises(
        ValueError,
        match="different currencies",
    ):
        analytics_service.analyze_product(product_id)
