
import sqlite3
from datetime import datetime, timezone


class ProductRepository:
    """
    Repository responsible for product database operations.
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

    def add_product(
        self,
        product_url: str,
        product_name: str,
    ) -> int:
        """
        Insert a product or update its name if it already exists.

        Products are identified by their unique URL.

        Args:
            product_url: URL of the product.
            product_name: Name of the product.

        Returns:
            Database ID of the inserted or existing product.

        Raises:
            ValueError: If the URL or product name is empty.
            sqlite3.Error: If a database operation fails.
        """
        if not product_url or not product_url.strip():
            raise ValueError("Product URL cannot be empty.")

        if not product_name or not product_name.strip():
            raise ValueError("Product name cannot be empty.")

        product_url = product_url.strip()
        product_name = product_name.strip()

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        with self.connection:
            self.connection.execute(
                """
                INSERT INTO products (
                    product_url,
                    product_name,
                    created_at
                )
                VALUES (?, ?, ?)

                ON CONFLICT(product_url)
                DO UPDATE SET
                    product_name = excluded.product_name
                """,
                (
                    product_url,
                    product_name,
                    created_at,
                ),
            )

            result = self.connection.execute(
                """
                SELECT id
                FROM products
                WHERE product_url = ?
                """,
                (product_url,),
            ).fetchone()

        return result["id"]

    def get_product_by_url(
        self,
        product_url: str,
    ) -> sqlite3.Row | None:
        """
        Retrieve a product using its URL.

        Args:
            product_url: URL of the product.

        Returns:
            Product row if found, otherwise None.
        """
        result = self.connection.execute(
            """
            SELECT *
            FROM products
            WHERE product_url = ?
            """,
            (product_url,),
        ).fetchone()

        return result

    def get_product_by_id(
        self,
        product_id: int,
    ) -> sqlite3.Row | None:
        """
        Retrieve a product using its database ID.

        Args:
            product_id: Database ID of the product.

        Returns:
            Product row if found, otherwise None.
        """
        result = self.connection.execute(
            """
            SELECT *
            FROM products
            WHERE id = ?
            """,
            (product_id,),
        ).fetchone()

        return result

    def get_all_products(self) -> list[sqlite3.Row]:
        """
        Retrieve all registered products.

        Returns:
            List of product rows ordered by database ID.
        """
        result = self.connection.execute(
            """
            SELECT *
            FROM products
            ORDER BY id
            """
        ).fetchall()

        return result
