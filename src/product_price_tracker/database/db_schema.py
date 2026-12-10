
import sqlite3


def initialize_database(
    connection: sqlite3.Connection,
) -> None:
    """
    Create the database tables and indexes.

    Args:
        connection: Active SQLite database connection.

    Raises:
        sqlite3.Error: If schema initialization fails.
    """

    with connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                product_url TEXT NOT NULL UNIQUE
                    CHECK (length(trim(product_url)) > 0),

                product_name TEXT NOT NULL
                    CHECK (length(trim(product_name)) > 0),

                created_at TEXT NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                product_id INTEGER NOT NULL,

                price_amount TEXT NOT NULL
                    CHECK (length(trim(price_amount)) > 0),

                currency TEXT NOT NULL
                    CHECK (length(currency) = 3),

                availability TEXT,

                collected_at TEXT NOT NULL,

                FOREIGN KEY (product_id)
                    REFERENCES products(id)
            )
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
            idx_price_history_product_date
            ON price_history (
                product_id,
                collected_at
            )
            """
        )
