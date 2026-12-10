
from dataclasses import dataclass
from pathlib import Path
import sqlite3

from product_price_tracker.config import DATABASE_PATH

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

from product_price_tracker.services.price_tracking_service import (
    PriceTrackingService,
)
from product_price_tracker.services.product_monitoring_service import (
    ProductMonitoringService,
)
from product_price_tracker.services.price_analytics_service import (
    PriceAnalyticsService,
)
from product_price_tracker.services.reporting_service import (
    ReportingService,
)
from product_price_tracker.cli import run_cli

import logging

from product_price_tracker.config import LOG_FILE
from product_price_tracker.utils.logger import setup_logger


logger = logging.getLogger(__name__)

@dataclass
class ApplicationServices:
    """Hold initialized application dependencies."""

    connection: sqlite3.Connection
    product_repository: ProductRepository
    price_history_repository: PriceHistoryRepository
    monitoring_service: ProductMonitoringService
    analytics_service: PriceAnalyticsService
    reporting_service: ReportingService

    def close(self) -> None:
        """Close the application database connection."""
        self.connection.close()


def create_application(db_path: str | Path = DATABASE_PATH,) -> ApplicationServices:
    """
    Initialize the database and construct application services.

    Args:
        db_path: Database file path or ':memory:'.

    Returns:
        ApplicationServices containing initialized dependencies.

    Raises:
        sqlite3.Error: If database initialization fails.
    """
    connection = create_connection(db_path)

    try:
        initialize_database(connection)

        # Initialize repositories.
        product_repository = ProductRepository(connection)

        price_history_repository = PriceHistoryRepository(connection)

        # Initialize business services.
        price_tracking_service = PriceTrackingService(price_history_repository)

        monitoring_service = ProductMonitoringService(
            product_repository,
            price_tracking_service,
        )

        analytics_service = PriceAnalyticsService(
            price_history_repository,
            product_repository,
        )

        reporting_service = ReportingService()

        return ApplicationServices(
            connection=connection,
            product_repository=product_repository,
            price_history_repository=price_history_repository,
            monitoring_service=monitoring_service,
            analytics_service=analytics_service,
            reporting_service=reporting_service,
        )

    except Exception:
        connection.close()
        raise





def main() -> None:
    """Initialize the application and run the CLI."""

    setup_logger(LOG_FILE)
    logger.info("Product Price Tracker starting.")

    application = None

    try:
        application = create_application()
        logger.info("Application initialized successfully.")

        run_cli(application)

    except Exception:
        logger.exception("Unexpected application error.")
        raise

    finally:
        try:
            if application is not None:
                application.close()
                logger.info("Application resources closed.")

        except sqlite3.Error:
            logger.exception("Failed to close application database connection.")

        finally:
            logger.info("Product Price Tracker stopped.")

if __name__ == "__main__":
    main()

