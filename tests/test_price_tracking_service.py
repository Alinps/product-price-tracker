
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


@pytest.fixture
def db_connection():
    """Create an initialized in-memory SQLite database."""
    connection = create_connection(":memory:")
    initialize_database(connection)

    yield connection

    connection.close()


@pytest.fixture
def product_id(db_connection):
    """Create a test product and return its database ID."""
    product_repository = ProductRepository(db_connection)

    return product_repository.add_product(
        product_url="https://books.toscrape.com/test-product.html",
        product_name="Test Product",
    )


@pytest.fixture
def price_history_repository(db_connection):
    """Provide a real price history repository."""
    return PriceHistoryRepository(db_connection)


@pytest.fixture
def tracking_service(price_history_repository):
    """Provide the price tracking service."""
    return PriceTrackingService(price_history_repository)


def test_first_price_observation(
    tracking_service,
    product_id,
):
    """First observation should have no previous price."""
    result = tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("51.77"),
        currency="GBP",
        availability="In stock",
    )

    assert result.status == "first_observation"
    assert result.previous_price is None
    assert result.current_price == Decimal("51.77")
    assert result.difference is None
    assert result.percentage_change is None


def test_price_decreases(
    tracking_service,
    product_id,
):
    """Detect a decrease in product price."""
    tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("51.77"),
        currency="GBP",
    )

    result = tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("49.99"),
        currency="GBP",
    )

    assert result.status == "decreased"
    assert result.previous_price == Decimal("51.77")
    assert result.current_price == Decimal("49.99")
    assert result.difference == Decimal("-1.78")


def test_price_increases(
    tracking_service,
    product_id,
):
    """Detect an increase in product price."""
    tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("49.99"),
        currency="GBP",
    )

    result = tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("51.77"),
        currency="GBP",
    )

    assert result.status == "increased"
    assert result.previous_price == Decimal("49.99")
    assert result.current_price == Decimal("51.77")
    assert result.difference == Decimal("1.78")


def test_price_remains_unchanged(
    tracking_service,
    product_id,
):
    """Detect an unchanged product price."""
    tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("51.77"),
        currency="GBP",
    )

    result = tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("51.77"),
        currency="GBP",
    )

    assert result.status == "unchanged"
    assert result.previous_price == Decimal("51.77")
    assert result.current_price == Decimal("51.77")
    assert result.difference == Decimal("0")
    assert result.percentage_change == Decimal("0")


def test_different_currency_raises_error(
    tracking_service,
    product_id,
    price_history_repository,
):
    """Reject comparison when the currency changes."""
    tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("51.77"),
        currency="GBP",
    )

    with pytest.raises(
        ValueError,
        match="different currencies",
    ):
        tracking_service.track_price(
            product_id=product_id,
            current_price=Decimal("60.00"),
            currency="USD",
        )

    history = price_history_repository.get_price_history(product_id)

    # The rejected observation must not be saved.
    assert len(history) == 1


def test_new_price_observation_is_stored(
    tracking_service,
    product_id,
    price_history_repository,
):
    """Verify that a new observation is persisted."""
    tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("51.77"),
        currency="GBP",
        availability="In stock",
    )

    latest_record = price_history_repository.get_latest_price(product_id)

    assert latest_record is not None
    assert latest_record["product_id"] == product_id
    assert latest_record["price_amount"] == "51.77"
    assert latest_record["currency"] == "GBP"
    assert latest_record["availability"] == "In stock"


def test_latest_observation_is_used_for_comparison(
    tracking_service,
    product_id,
    price_history_repository,
):
    """Compare against the latest observation, not the first one."""
    tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("60.00"),
        currency="GBP",
    )

    tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("55.00"),
        currency="GBP",
    )

    result = tracking_service.track_price(
        product_id=product_id,
        current_price=Decimal("52.00"),
        currency="GBP",
    )

    assert result.status == "decreased"
    assert result.previous_price == Decimal("55.00")
    assert result.current_price == Decimal("52.00")
    assert result.difference == Decimal("-3.00")

    history = price_history_repository.get_price_history(product_id)

    assert len(history) == 3
