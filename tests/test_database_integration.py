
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
def database(tmp_path):
    """
    Create a temporary database with initialized schema
    and repository instances.
    """
    db_path = tmp_path / "integration_test.db"

    connection = create_connection(db_path)
    initialize_database(connection)

    product_repository = ProductRepository(connection)
    price_repository = PriceHistoryRepository(connection)

    yield (
        connection,
        product_repository,
        price_repository,
    )

    connection.close()


def test_complete_product_price_workflow(database):
    """
    Verify product registration and price history workflow.
    """
    _, product_repository, price_repository = database

    # Register a product.
    product_id = product_repository.add_product(
        "https://example.com/book",
        "Example Book",
    )

    # Record initial price.
    price_repository.add_price_record(
        product_id,
        Decimal("51.77"),
        "GBP",
        "In stock",
    )

    # Record a price reduction.
    price_repository.add_price_record(
        product_id,
        Decimal("49.99"),
        "GBP",
        "In stock",
    )

    # Retrieve product.
    product = product_repository.get_product_by_id(
        product_id
    )

    # Retrieve complete price history.
    history = price_repository.get_price_history(
        product_id
    )

    # Retrieve latest price.
    latest_price = price_repository.get_latest_price(
        product_id
    )

    assert product["product_name"] == "Example Book"

    assert len(history) == 2

    assert history[0]["price_amount"] == "51.77"
    assert history[1]["price_amount"] == "49.99"

    assert latest_price["price_amount"] == "49.99"


def test_multiple_products_have_independent_price_history(
    database,
):
    """
    Verify that price observations belong to the
    correct products.
    """
    _, product_repository, price_repository = database

    first_product_id = product_repository.add_product(
        "https://example.com/book1",
        "Book One",
    )

    second_product_id = product_repository.add_product(
        "https://example.com/book2",
        "Book Two",
    )

    price_repository.add_price_record(
        first_product_id,
        Decimal("30.00"),
        "GBP",
    )

    price_repository.add_price_record(
        first_product_id,
        Decimal("25.00"),
        "GBP",
    )

    price_repository.add_price_record(
        second_product_id,
        Decimal("50.00"),
        "GBP",
    )

    first_history = price_repository.get_price_history(
        first_product_id
    )

    second_history = price_repository.get_price_history(
        second_product_id
    )

    assert len(first_history) == 2
    assert len(second_history) == 1

    assert first_history[1]["price_amount"] == "25.00"
    assert second_history[0]["price_amount"] == "50.00"


def test_latest_prices_across_multiple_products(database):
    """
    Verify retrieval of the latest observation for each product.
    """
    _, product_repository, price_repository = database

    first_product_id = product_repository.add_product(
        "https://example.com/book1",
        "Book One",
    )

    second_product_id = product_repository.add_product(
        "https://example.com/book2",
        "Book Two",
    )

    price_repository.add_price_record(
        first_product_id,
        Decimal("40.00"),
        "GBP",
    )

    price_repository.add_price_record(
        first_product_id,
        Decimal("35.00"),
        "GBP",
    )

    price_repository.add_price_record(
        second_product_id,
        Decimal("60.00"),
        "GBP",
    )

    latest_prices = price_repository.get_all_latest_prices()

    prices_by_product = {
        row["product_id"]: row["price_amount"]
        for row in latest_prices
    }

    assert len(latest_prices) == 2
    assert prices_by_product[first_product_id] == "35.00"
    assert prices_by_product[second_product_id] == "60.00"


def test_product_and_price_history_persist_after_reconnection(
    tmp_path,
):
    """
    Verify that data remains available after closing
    and reopening the database connection.
    """
    db_path = tmp_path / "persistent_test.db"

    # First connection: insert data.
    connection = create_connection(db_path)
    initialize_database(connection)

    product_repository = ProductRepository(connection)
    price_repository = PriceHistoryRepository(connection)

    product_id = product_repository.add_product(
        "https://example.com/book",
        "Example Book",
    )

    price_repository.add_price_record(
        product_id,
        Decimal("51.77"),
        "GBP",
    )

    connection.close()

    # Second connection: retrieve existing data.
    new_connection = create_connection(db_path)

    try:
        initialize_database(new_connection)

        new_product_repository = ProductRepository(
            new_connection
        )

        new_price_repository = PriceHistoryRepository(
            new_connection
        )

        product = new_product_repository.get_product_by_id(
            product_id
        )

        price = new_price_repository.get_latest_price(
            product_id
        )

        assert product is not None
        assert product["product_name"] == "Example Book"

        assert price is not None
        assert price["price_amount"] == "51.77"

    finally:
        new_connection.close()


def test_product_without_price_history(database):
    """
    Verify that a registered product can exist
    without any price observations.
    """
    _, product_repository, price_repository = database

    product_id = product_repository.add_product(
        "https://example.com/book",
        "Example Book",
    )

    latest_price = price_repository.get_latest_price(
        product_id
    )

    history = price_repository.get_price_history(
        product_id
    )

    assert latest_price is None
    assert history == []


def test_unchanged_price_is_recorded_in_database(database):
    """
    Verify that repeated identical prices are retained.
    """
    _, product_repository, price_repository = database

    product_id = product_repository.add_product(
        "https://example.com/book",
        "Example Book",
    )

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

    history = price_repository.get_price_history(
        product_id
    )

    assert len(history) == 2

    assert all(
        record["price_amount"] == "51.77"
        for record in history
    )
