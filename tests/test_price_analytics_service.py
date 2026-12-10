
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
def product_repository(db_connection):
    """Create a product repository."""
    return ProductRepository(db_connection)


@pytest.fixture
def price_repository(db_connection):
    """Create a price history repository."""
    return PriceHistoryRepository(db_connection)


@pytest.fixture
def product_id(product_repository):
    """Create a test product."""
    return product_repository.add_product(
        product_url="https://books.toscrape.com/test-product.html",
        product_name="Test Product",
    )


@pytest.fixture
def analytics_service(price_repository, product_repository):
    """Create the analytics service."""
    return PriceAnalyticsService(
        price_history_repository=price_repository,
        product_repository=product_repository,
    )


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


def create_product(product_repository, name):
    """Create an additional test product."""
    slug = name.lower().replace(" ", "-")

    return product_repository.add_product(
        product_url=f"https://books.toscrape.com/{slug}.html",
        product_name=name,
    )


# --------------------------------------------------
# Individual product price analysis tests
# --------------------------------------------------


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


# --------------------------------------------------
# Multiple-product price reduction tests
# --------------------------------------------------


def test_get_price_reductions_returns_products_in_descending_order(
    product_repository,
    price_repository,
    analytics_service,
):
    product_a = create_product(product_repository, "Product A")
    product_b = create_product(product_repository, "Product B")
    product_c = create_product(product_repository, "Product C")
    product_d = create_product(product_repository, "Product D")

    add_price_observation(price_repository, product_a, "100.00")
    add_price_observation(price_repository, product_a, "70.00")

    add_price_observation(price_repository, product_b, "80.00")
    add_price_observation(price_repository, product_b, "65.00")

    add_price_observation(price_repository, product_c, "50.00")
    add_price_observation(price_repository, product_c, "45.00")

    add_price_observation(price_repository, product_d, "40.00")
    add_price_observation(price_repository, product_d, "50.00")

    results = analytics_service.get_price_reductions()

    assert [result.product_id for result in results] == [
        product_a,
        product_b,
        product_c,
    ]

    assert [result.price_change for result in results] == [
        Decimal("-30.00"),
        Decimal("-15.00"),
        Decimal("-5.00"),
    ]


def test_get_price_reductions_respects_limit(
    product_repository,
    price_repository,
    analytics_service,
):
    product_a = create_product(product_repository, "Product A")
    product_b = create_product(product_repository, "Product B")

    add_price_observation(price_repository, product_a, "100.00")
    add_price_observation(price_repository, product_a, "70.00")

    add_price_observation(price_repository, product_b, "80.00")
    add_price_observation(price_repository, product_b, "60.00")

    results = analytics_service.get_price_reductions(limit=1)

    assert len(results) == 1
    assert results[0].product_id == product_a


def test_get_price_reductions_returns_empty_list_when_no_reductions(
    product_repository,
    price_repository,
    analytics_service,
):
    product_id = create_product(product_repository, "Product A")

    add_price_observation(price_repository, product_id, "50.00")
    add_price_observation(price_repository, product_id, "60.00")

    results = analytics_service.get_price_reductions()

    assert results == []


@pytest.mark.parametrize("limit", [0, -1])
def test_get_price_reductions_rejects_invalid_limit(
    analytics_service,
    limit,
):
    with pytest.raises(ValueError, match="positive integer"):
        analytics_service.get_price_reductions(limit=limit)
