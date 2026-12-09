
# Product Price Tracker

A Python automation application that monitors product
prices from permitted websites and maintains historical
price records using SQLite.

## Features

- Fetch product webpages using HTTP requests.
- Extract product information using BeautifulSoup.
- Identify price changes.
- Maintain historical price records.
- Monitor multiple products.
- Generate price reduction reports.

## Technologies

- Python 3.12+
- Requests
- BeautifulSoup4
- SQLite
- Pytest

## Installation

Clone the repository and enter the project directory.

Create a virtual environment:

    python3 -m venv .venv

Activate it:

    source .venv/bin/activate

Install dependencies:

    python -m pip install -e ".[dev]"

## Running the application

    python -m product_price_tracker.main

## Running tests

    pytest -v

## Database

SQLite will be used for storing product information
and historical price observations.

## Initial scraping target

https://books.toscrape.com/

## Project status

Development in progress.
