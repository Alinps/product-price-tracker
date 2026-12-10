
import sqlite3

import pytest

from product_price_tracker.database.db_connection import (
    create_connection,
)


def test_create_connection_success(tmp_path):
    db_path = tmp_path / "test.db"

    connection = create_connection(db_path)

    try:
        assert isinstance(
            connection,
            sqlite3.Connection,
        )
        assert db_path.exists()
    finally:
        connection.close()


def test_create_connection_creates_parent_directory(
    tmp_path,
):
    db_path = (
        tmp_path
        / "nested"
        / "database"
        / "test.db"
    )

    connection = create_connection(db_path)

    try:
        assert db_path.exists()
    finally:
        connection.close()


def test_create_connection_in_memory_database():
    connection = create_connection(":memory:")

    try:
        result = connection.execute(
            "SELECT 1 AS value"
        ).fetchone()

        assert result["value"] == 1
    finally:
        connection.close()


def test_create_connection_uses_row_factory(tmp_path):
    db_path = tmp_path / "test.db"

    connection = create_connection(db_path)

    try:
        assert connection.row_factory is sqlite3.Row
    finally:
        connection.close()


def test_create_connection_enables_foreign_keys(
    tmp_path,
):
    db_path = tmp_path / "test.db"

    connection = create_connection(db_path)

    try:
        result = connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()

        assert result[0] == 1
    finally:
        connection.close()


def test_create_connection_rejects_empty_path():
    with pytest.raises(
        ValueError,
        match="Database path cannot be empty",
    ):
        create_connection("")


def test_create_connection_rejects_whitespace_path():
    with pytest.raises(
        ValueError,
        match="Database path cannot be empty",
    ):
        create_connection("   ")
