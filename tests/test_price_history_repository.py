
import sqlite3
from decimal import Decimal

import pytest

from product_price_tracker.database.db_connection import (
    create_connection,
)
from product_price_tracker.database.db_schema import (
    initialize_database,
)
from product_price_tracker.database.product_repository import (
    ProductRepository,
)
from product_price_tracker.database.price_history_repository import (
    PriceHistoryRepository,
)


@pytest.fixture
def repositories():
    connection = create_connection(":memory:")
    initialize_database(connection)

    product_repository = ProductRepository(connection)
    price_repository = PriceHistoryRepository(connection)

    yield product_repository, price_repository

    connection.close()


def create_product(product_repository):
    return product_repository.add_product(
        "https://example.com/book",
        "Example Book",
    )


def test_add_price_record_success(repositories):
    product_repository, price_repository = repositories

    product_id = create_product(product_repository)

    record_id = price_repository.add_price_record(
        product_id,
        Decimal("51.77"),
        "GBP",
        "In stock",
    )

    assert record_id > 0

    record = price_repository.get_latest_price(product_id)

    assert record["price_amount"] == "51.77"
    assert record["currency"] == "GBP"
    assert record["availability"] == "In stock"


def test_add_price_record_without_availability(repositories):
    product_repository, price_repository = repositories

    product_id = create_product(product_repository)

    price_repository.add_price_record(
        product_id,
        Decimal("51.77"),
        "GBP",
    )

    record = price_repository.get_latest_price(product_id)

    assert record["availability"] is None


def test_add_price_record_preserves_decimal_precision(
    repositories,
):
    product_repository, price_repository = repositories

    product_id = create_product(product_repository)

    price_repository.add_price_record(
        product_id,
        Decimal("19.999"),
        "GBP",
    )

    record = price_repository.get_latest_price(product_id)

    assert record["price_amount"] == "19.999"


def test_add_price_record_normalizes_currency(repositories):
    product_repository, price_repository = repositories

    product_id = create_product(product_repository)

    price_repository.add_price_record(
        product_id,
        Decimal("51.77"),
        "gbp",
    )

    record = price_repository.get_latest_price(product_id)

    assert record["currency"] == "GBP"


def test_add_price_record_rejects_negative_price(repositories):
    product_repository, price_repository = repositories

    product_id = create_product(product_repository)

    with pytest.raises(ValueError):
        price_repository.add_price_record(
            product_id,
            Decimal("-10.00"),
            "GBP",
        )


@pytest.mark.parametrize(
    "invalid_price",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_add_price_record_rejects_non_finite_price(
    repositories,
    invalid_price,
):
    product_repository, price_repository = repositories

    product_id = create_product(product_repository)

    with pytest.raises(ValueError):
        price_repository.add_price_record(
            product_id,
            invalid_price,
            "GBP",
        )


def test_add_price_record_rejects_invalid_currency(
    repositories,
):
    product_repository, price_repository = repositories

    product_id = create_product(product_repository)

    with pytest.raises(ValueError):
        price_repository.add_price_record(
            product_id,
            Decimal("51.77"),
            "GB",
        )


def test_add_price_record_rejects_missing_product(
    repositories,
):
    _, price_repository = repositories

    with pytest.raises(sqlite3.IntegrityError):
        price_repository.add_price_record(
            999,
            Decimal("51.77"),
            "GBP",
        )


def test_get_latest_price_returns_none_when_no_history(
    repositories,
):
    product_repository, price_repository = repositories

    product_id = create_product(product_repository)

    record = price_repository.get_latest_price(product_id)

    assert record is None


def test_get_price_history_returns_all_records(repositories):
    product_repository, price_repository = repositories

    product_id = create_product(product_repository)

    price_repository.add_price_record(
        product_id,
        Decimal("51.77"),
        "GBP",
    )

    price_repository.add_price_record(
        product_id,
        Decimal("49.99"),
        "GBP",
    )

    history = price_repository.get_price_history(product_id)

    assert len(history) == 2
    assert history[0]["price_amount"] == "51.77"
    assert history[1]["price_amount"] == "49.99"


def test_unchanged_prices_are_stored_separately(repositories):
    product_repository, price_repository = repositories

    product_id = create_product(product_repository)

    price_repository.add_price_record(
        product_id,
        Decimal("51.77"),
        "GBP",
    )

    price_repository.add_price_record(
        product_id,
        Decimal("51.77"),
        "GBP",
    )

    history = price_repository.get_price_history(product_id)

    assert len(history) == 2


def test_get_all_latest_prices(repositories):
    product_repository, price_repository = repositories

    product_one = product_repository.add_product(
        "https://example.com/book1",
        "Book One",
    )

    product_two = product_repository.add_product(
        "https://example.com/book2",
        "Book Two",
    )

    price_repository.add_price_record(
        product_one,
        Decimal("51.77"),
        "GBP",
    )

    price_repository.add_price_record(
        product_one,
        Decimal("49.99"),
        "GBP",
    )

    price_repository.add_price_record(
        product_two,
        Decimal("25.00"),
        "GBP",
    )

    latest_prices = price_repository.get_all_latest_prices()

    assert len(latest_prices) == 2
    assert latest_prices[0]["price_amount"] == "49.99"
    assert latest_prices[1]["price_amount"] == "25.00"
