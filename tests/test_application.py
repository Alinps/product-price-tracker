
import sqlite3

import pytest

from product_price_tracker.main import (
    ApplicationServices,
    create_application,
)


def test_create_application_with_in_memory_database():
    application = create_application(":memory:")

    try:
        assert isinstance(application, ApplicationServices)

        assert application.connection is not None
        assert application.product_repository is not None
        assert application.price_history_repository is not None
        assert application.monitoring_service is not None
        assert application.analytics_service is not None
        assert application.reporting_service is not None

    finally:
        application.close()


def test_create_application_initializes_database():
    application = create_application(":memory:")

    try:
        tables = application.connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

        table_names = {
            table["name"]
            for table in tables
        }

        assert "products" in table_names
        assert "price_history" in table_names

    finally:
        application.close()


def test_create_application_with_file_database(tmp_path):
    database_path = tmp_path / "data" / "test.db"

    application = create_application(database_path)

    try:
        assert database_path.exists()

    finally:
        application.close()


def test_application_close_closes_database_connection():
    application = create_application(":memory:")

    application.close()

    with pytest.raises(sqlite3.ProgrammingError):
        application.connection.execute("SELECT 1")
