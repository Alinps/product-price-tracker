
from __future__ import annotations

import sqlite3
from collections.abc import Callable
from typing import TYPE_CHECKING

import requests

from product_price_tracker.services.scraper import ProductExtractionError

import logging

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from product_price_tracker.main import ApplicationServices


InputFunction = Callable[[str], str]
OutputFunction = Callable[[str], None]


def display_menu(output_fn: OutputFunction) -> None:
    """Display the main application menu."""
    output_fn("\n" + "=" * 50)
    output_fn("             PRODUCT PRICE TRACKER")
    output_fn("=" * 50)
    output_fn("1. Track a new product")
    output_fn("2. View individual product price report")
    output_fn("3. View price reduction report")
    output_fn("4. List registered products")
    output_fn("5. Exit")
    output_fn("=" * 50)


def track_product(
    application: ApplicationServices,
    input_fn: InputFunction,
    output_fn: OutputFunction,
) -> None:
    """Collect a product URL and track its current price."""

    

    product_url = input_fn("Enter product URL: ").strip()

    if not product_url:
        output_fn("Product URL cannot be empty.")
        return
    logger.info("Starting product tracking: %s", product_url)

    result = application.monitoring_service.track_product(product_url)

    output_fn("\nProduct tracked successfully.")
    output_fn(f"Product: {result.product_name}")
    output_fn(f"Product ID: {result.product_id}")
    output_fn(f"Current price: {result.current_price} {result.currency}")
    output_fn(f"Price status: {result.comparison.status}")

    logger.info("Product tracked successfully. Product ID: %s",result.product_id,)


def display_product_report(
    application: ApplicationServices,
    input_fn: InputFunction,
    output_fn: OutputFunction,
) -> None:
    """Generate and display an individual product report."""
    product_id_text = input_fn("Enter product ID: ").strip()

    try:
        product_id = int(product_id_text)
    except ValueError:
        output_fn("Invalid product ID. Please enter a number.")
        return

    if product_id <= 0:
        output_fn("Product ID must be a positive integer.")
        return

    product = application.product_repository.get_product_by_id(product_id)

    if product is None:
        output_fn(f"No product found with ID {product_id}.")
        return

    analysis = application.analytics_service.analyze_product(product_id)

    report = application.reporting_service.generate_product_report(analysis)

    output_fn(f"\nProduct: {product['product_name']}")
    output_fn(report)


def display_price_reduction_report(
    application: ApplicationServices,
    output_fn: OutputFunction,
) -> None:
    """Generate and display the price reduction report."""
    analyses = application.analytics_service.get_price_reductions()

    report = application.reporting_service.generate_price_reduction_report(analyses)

    output_fn(report)


def display_registered_products(
    application: ApplicationServices,
    output_fn: OutputFunction,
) -> None:
    """Display all registered products."""
    products = application.product_repository.get_all_products()

    if not products:
        output_fn("No products have been registered yet.")
        return

    output_fn("\nREGISTERED PRODUCTS")
    output_fn("-" * 50)

    for product in products:
        output_fn(
            f"ID: {product['id']} | "
            f"Name: {product['product_name']} | "
            f"URL: {product['product_url']}"
        )


def run_cli(
    application: ApplicationServices,
    input_fn: InputFunction = input,
    output_fn: OutputFunction = print,
) -> None:
    """Run the interactive command-line application."""
    output_fn("Welcome to Product Price Tracker!")

    while True:
        display_menu(output_fn)

        try:
            choice = input_fn("Select an option (1-5): ").strip()

            if choice == "1":
                track_product(application, input_fn, output_fn)

            elif choice == "2":
                display_product_report(
                    application,
                    input_fn,
                    output_fn,
                )

            elif choice == "3":
                display_price_reduction_report(
                    application,
                    output_fn,
                )

            elif choice == "4":
                display_registered_products(
                    application,
                    output_fn,
                )

            elif choice == "5":
                output_fn("Thank you for using Product Price Tracker.")
                break

            else:
                logger.warning("Invalid menu option entered: %s", choice)
                output_fn("Invalid option. Please select between 1 and 5.")

        except (
            ValueError,
            requests.RequestException,
            ProductExtractionError,
            sqlite3.Error,
        ) as exc:
            logger.warning("CLI operation failed: %s", error)
            output_fn(f"Operation failed: {error}")

        except (EOFError, KeyboardInterrupt):
            output_fn("\nApplication interrupted. Exiting.")
            break
