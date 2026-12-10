
import sqlite3

import pytest

from product_price_tracker.database.db_connection import (
    create_connection,
)
from product_price_tracker.database.db_schema import (
    initialize_database,
)


@pytest.fixture
def db_connection():
    connection = create_connection(":memory:")
    initialize_database(connection)

    yield connection

    connection.close()


def test_initialize_database_creates_products_table(
    db_connection,
):
    result = db_connection.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name = 'products'
        """
    ).fetchone()

    assert result is not None


def test_initialize_database_creates_price_history_table(
    db_connection,
):
    result = db_connection.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name = 'price_history'
        """
    ).fetchone()

    assert result is not None


def test_products_table_columns(db_connection):
    result = db_connection.execute(
        "PRAGMA table_info(products)"
    ).fetchall()

    column_names = [
        row["name"] for row in result
    ]

    assert column_names == [
        "id",
        "product_url",
        "product_name",
        "created_at",
    ]


def test_price_history_table_columns(db_connection):
    result = db_connection.execute(
        "PRAGMA table_info(price_history)"
    ).fetchall()

    column_names = [
        row["name"] for row in result
    ]

    assert column_names == [
        "id",
        "product_id",
        "price_amount",
        "currency",
        "availability",
        "collected_at",
    ]


def test_product_url_must_be_unique(db_connection):
    product = (
        "https://example.com/book",
        "Example Book",
        "2026-12-10T10:00:00+00:00",
    )

    db_connection.execute(
        """
        INSERT INTO products (
            product_url,
            product_name,
            created_at
        )
        VALUES (?, ?, ?)
        """,
        product,
    )

    with pytest.raises(sqlite3.IntegrityError):
        db_connection.execute(
            """
            INSERT INTO products (
                product_url,
                product_name,
                created_at
            )
            VALUES (?, ?, ?)
            """,
            product,
        )


def test_price_history_requires_existing_product(
    db_connection,
):
    with pytest.raises(sqlite3.IntegrityError):
        db_connection.execute(
            """
            INSERT INTO price_history (
                product_id,
                price_amount,
                currency,
                availability,
                collected_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                999,
                "51.77",
                "GBP",
                "In stock",
                "2026-12-10T10:00:00+00:00",
            ),
        )


def test_price_history_allows_nullable_availability(
    db_connection,
):
    cursor = db_connection.execute(
        """
        INSERT INTO products (
            product_url,
            product_name,
            created_at
        )
        VALUES (?, ?, ?)
        """,
        (
            "https://example.com/book",
            "Example Book",
            "2026-12-10T10:00:00+00:00",
        ),
    )

    product_id = cursor.lastrowid

    db_connection.execute(
        """
        INSERT INTO price_history (
            product_id,
            price_amount,
            currency,
            availability,
            collected_at
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            product_id,
            "51.77",
            "GBP",
            None,
            "2026-12-10T10:00:00+00:00",
        ),
    )

    result = db_connection.execute(
        """
        SELECT availability
        FROM price_history
        WHERE product_id = ?
        """,
        (product_id,),
    ).fetchone()

    assert result["availability"] is None


def test_initialize_database_is_idempotent(
    db_connection,
):
    # Initial database creation happened in the fixture.
    # Running initialization again should not fail.
    initialize_database(db_connection)

    result = db_connection.execute(
        """
        SELECT COUNT(*)
        FROM sqlite_master
        WHERE type = 'table'
        AND name IN ('products', 'price_history')
        """
    ).fetchone()

    assert result[0] == 2


def test_price_history_index_exists(db_connection):
    result = db_connection.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'index'
        AND name = 'idx_price_history_product_date'
        """
    ).fetchone()

    assert result is not None
