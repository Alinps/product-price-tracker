
import sqlite3
from pathlib import Path


DEFAULT_TIMEOUT = 5.0


def create_connection(
    db_path: str | Path,
) -> sqlite3.Connection:
    """
    Create and return an SQLite database connection.

    Args:
        db_path: Path to the SQLite database file.
                 Use ':memory:' for an in-memory database.

    Returns:
        An active SQLite database connection.

    Raises:
        ValueError: If the database path is empty.
        OSError: If the database directory cannot be created.
        sqlite3.Error: If the database connection fails.
    """
    database_path = str(db_path)

    if not database_path.strip():
        raise ValueError("Database path cannot be empty.")

    # Create the parent directory for file-based databases.
    if database_path != ":memory:":
        Path(database_path).parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    connection = sqlite3.connect(
        database_path,
        timeout=DEFAULT_TIMEOUT,
    )

    try:
        # Return query results using column names.
        connection.row_factory = sqlite3.Row

        # Enable foreign key constraints.
        connection.execute("PRAGMA foreign_keys = ON")

        return connection

    except sqlite3.Error:
        connection.close()
        raise
