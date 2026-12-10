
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


@pytest.fixture
def repository():
    connection = create_connection(":memory:")
    initialize_database(connection)

    product_repository = ProductRepository(
        connection
    )

    yield product_repository

    connection.close()


def test_add_product_success(repository):
    product_id = repository.add_product(
        "https://example.com/book",
        "Example Book",
    )

    product = repository.get_product_by_id(
        product_id
    )

    assert product is not None
    assert product["product_name"] == "Example Book"
    assert product["product_url"] == (
        "https://example.com/book"
    )


def test_add_duplicate_product_returns_same_id(
    repository,
):
    first_id = repository.add_product(
        "https://example.com/book",
        "Example Book",
    )

    second_id = repository.add_product(
        "https://example.com/book",
        "Example Book",
    )

    assert first_id == second_id


def test_add_product_updates_existing_name(
    repository,
):
    first_id = repository.add_product(
        "https://example.com/book",
        "Example Book",
    )

    second_id = repository.add_product(
        "https://example.com/book",
        "Updated Book Name",
    )

    product = repository.get_product_by_id(
        second_id
    )

    assert first_id == second_id
    assert product["product_name"] == "Updated Book Name"


def test_get_product_by_url(repository):
    repository.add_product(
        "https://example.com/book",
        "Example Book",
    )

    product = repository.get_product_by_url(
        "https://example.com/book"
    )

    assert product is not None
    assert product["product_name"] == "Example Book"


def test_get_product_by_url_returns_none_when_missing(
    repository,
):
    product = repository.get_product_by_url(
        "https://example.com/missing"
    )

    assert product is None


def test_get_product_by_id_returns_none_when_missing(
    repository,
):
    product = repository.get_product_by_id(999)

    assert product is None


def test_get_all_products(repository):
    repository.add_product(
        "https://example.com/book1",
        "Book One",
    )

    repository.add_product(
        "https://example.com/book2",
        "Book Two",
    )

    products = repository.get_all_products()

    assert len(products) == 2
    assert products[0]["product_name"] == "Book One"
    assert products[1]["product_name"] == "Book Two"


@pytest.mark.parametrize(
    ("product_url", "product_name"),
    [
        ("", "Example Book"),
        ("   ", "Example Book"),
        ("https://example.com/book", ""),
        ("https://example.com/book", "   "),
    ],
)
def test_add_product_rejects_empty_values(
    repository,
    product_url,
    product_name,
):
    with pytest.raises(ValueError):
        repository.add_product(
            product_url,
            product_name,
        )
