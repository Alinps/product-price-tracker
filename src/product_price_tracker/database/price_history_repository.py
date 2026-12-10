
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation


class PriceHistoryRepository:
    """
    Repository responsible for price history operations.
    """

    def __init__(
        self,
        connection: sqlite3.Connection,
    ) -> None:
        """
        Initialize the repository.

        Args:
            connection: Active SQLite database connection.
        """
        self.connection = connection

    def add_price_record(
        self,
        product_id: int,
        price_amount: Decimal,
        currency: str,
        availability: str | None = None,
    ) -> int:
        """
        Insert a new price observation.

        Args:
            product_id: ID of the tracked product.
            price_amount: Product price represented as Decimal.
            currency: Three-letter currency code.
            availability: Optional product availability.

        Returns:
            ID of the inserted price history record.

        Raises:
            ValueError: If the price or currency is invalid.
            sqlite3.IntegrityError: If the product does not exist.
            sqlite3.Error: If a database operation fails.
        """
        try:
            price_amount = Decimal(str(price_amount))
        except (InvalidOperation, ValueError):
            raise ValueError("Invalid price amount.") from None

        if not price_amount.is_finite() or price_amount < 0:
            raise ValueError(
                "Price must be a finite, non-negative value."
            )

        currency = currency.strip().upper()

        if len(currency) != 3 or not currency.isalpha():
            raise ValueError(
                "Currency must be a three-letter code."
            )

        collected_at = datetime.now(
            timezone.utc
        ).isoformat()

        with self.connection:
            cursor = self.connection.execute(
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
                    str(price_amount),
                    currency,
                    availability,
                    collected_at,
                ),
            )

        return cursor.lastrowid

    def get_latest_price(
        self,
        product_id: int,
    ) -> sqlite3.Row | None:
        """
        Retrieve the latest price observation for a product.

        Args:
            product_id: ID of the tracked product.

        Returns:
            Latest price record or None if no history exists.
        """
        return self.connection.execute(
            """
            SELECT *
            FROM price_history
            WHERE product_id = ?
            ORDER BY collected_at DESC, id DESC
            LIMIT 1
            """,
            (product_id,),
        ).fetchone()

    def get_price_history(
        self,
        product_id: int,
    ) -> list[sqlite3.Row]:
        """
        Retrieve all price observations for a product.

        Args:
            product_id: ID of the tracked product.

        Returns:
            Price observations ordered from oldest to newest.
        """
        return self.connection.execute(
            """
            SELECT *
            FROM price_history
            WHERE product_id = ?
            ORDER BY collected_at ASC, id ASC
            """,
            (product_id,),
        ).fetchall()

    def get_all_latest_prices(
        self,
    ) -> list[sqlite3.Row]:
        """
        Retrieve the latest price observation for every product
        that has at least one price record.

        Returns:
            Latest price observations across all tracked products.
        """
        return self.connection.execute(
            """
            SELECT ph.*
            FROM price_history AS ph
            INNER JOIN (
                SELECT
                    product_id,
                    MAX(id) AS latest_id
                FROM price_history
                GROUP BY product_id
            ) AS latest
            ON ph.id = latest.latest_id
            ORDER BY ph.product_id
            """
        ).fetchall()
