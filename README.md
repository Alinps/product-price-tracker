# Product Price Tracker

A Python-based application for scraping product information, tracking price changes, storing historical price records, and generating price analysis reports through an interactive command-line interface.

## Features

- **Web scraping:** Extract product names, prices, and availability from supported product pages.
- **Product registration:** Register products and maintain their records in SQLite.
- **Price tracking:** Record price observations over time.
- **Price comparison:** Compare current prices with previous observations.
- **Price analytics:** Calculate minimum, maximum, average, and percentage price changes.
- **Price reduction analysis:** Identify products whose prices have decreased.
- **Reporting:** Generate individual product reports and price reduction reports.
- **Interactive CLI:** Perform tracking and reporting operations through a menu.
- **Centralized logging:** Record application events and errors in rotating log files.
- **Error handling:** Handle expected scraping, network, validation, and database errors.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Application development |
| Requests | HTTP requests |
| BeautifulSoup4 | HTML parsing |
| SQLite | Persistent data storage |
| Logging | Application logging |
| Pytest | Automated testing |

## Project Structure

```text
product-price-tracker/
│
├── src/
│   └── product_price_tracker/
│       ├── __init__.py
│       ├── main.py
│       ├── config.py
│       ├── cli.py
│       │
│       ├── database/
│       │   ├── db_connection.py
│       │   ├── db_schema.py
│       │   ├── product_repository.py
│       │   └── price_history_repository.py
│       │
│       ├── models/
│       │
│       ├── services/
│       │   ├── scraper.py
│       │   ├── product_monitoring_service.py
│       │   ├── price_tracking_service.py
│       │   ├── price_comparison.py
│       │   ├── price_analytics_service.py
│       │   └── reporting_service.py
│       │
│       └── utils/
│           ├── logger.py
│           └── price_parser.py
│
├── tests/
│
├── data/
│   └── .gitkeep
│
├── logs/
│   └── .gitkeep
│
├── docs/
│   └── ARCHITECTURE.md
│
├── .gitignore
├── .python-version
├── pyproject.toml
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone git@github.com:Alinps/product-price-tracker.git

cd product-price-tracker
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it on Linux:

```bash
source .venv/bin/activate
```

On Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

Install the application and development dependencies:

```bash
python -m pip install --upgrade pip

pip install -e ".[dev]"
```

## Configuration

The application uses the following default paths:

| Configuration | Default |
|---|---|
| Database | `data/product_prices.db` |
| Log directory | `logs/` |
| Log file | `logs/app.log` |

### Custom database path

The database location can be changed using the `PRODUCT_PRICE_TRACKER_DB` environment variable.

Linux:

```bash
export PRODUCT_PRICE_TRACKER_DB=/path/to/custom_database.db
```

Windows PowerShell:

```powershell
$env:PRODUCT_PRICE_TRACKER_DB="C:\path\to\custom_database.db"
```

The application creates the database directory when necessary.

## Running the Application

Start the application from the project root:

```bash
python -m product_price_tracker.main
```

The application displays an interactive menu:

```text
==================================================
             PRODUCT PRICE TRACKER
==================================================
1. Track a new product
2. View individual product price report
3. View price reduction report
4. List registered products
5. Exit
==================================================
```

### Menu options

**1. Track a new product**

Enter a supported product page URL. The application extracts product information, registers the product if necessary, and records its price observation.

**2. View individual product price report**

Enter a registered product ID to view its historical price analysis.

**3. View price reduction report**

Display products with recorded price reductions, ordered by the magnitude of their reductions.

**4. List registered products**

Display all products registered in the database.

**5. Exit**

Close the application and its database connection.

## Web Scraping Test Website

For development and testing, use:

[Books to Scrape](https://books.toscrape.com/)

Example product URL:

```text
https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html
```

This website is designed for practicing web scraping.

**Note:** The scraper depends on the HTML structure of supported product pages. It should not be assumed to work with every e-commerce website. Always respect website terms of service, robots.txt policies, and applicable access restrictions.

## Database Design

The application uses SQLite with two primary tables.

### Products

Stores registered product information.

Typical fields:

- Product ID
- Product name
- Product URL
- Creation timestamp

### Price History

Stores historical price observations.

Typical fields:

- Observation ID
- Product ID
- Price amount
- Currency
- Availability
- Observation timestamp

The price history table references the products table through a foreign key.

## Logging

Application logging is implemented using Python's built-in `logging` module.

Log location:

```text
logs/app.log
```

The application uses:

- INFO for application events.
- WARNING for recoverable operational failures.
- ERROR for errors.
- Exception logging with tracebacks for unexpected failures.

A rotating file handler limits individual log files to 5 MB and retains up to three backup files.

## Testing

The project uses pytest.

Run the complete test suite:

```bash
pytest -v
```

Run a specific test module:

```bash
pytest -v tests/test_cli.py
```

Display test discovery information:

```bash
pytest --collect-only -q
```

## Development Practices

The project follows these engineering practices:

- Separation of concerns.
- Reusable service and repository components.
- Type hints and meaningful naming.
- Centralized configuration.
- Exception handling and structured logging.
- SQLite transactions and foreign-key constraints.
- Automated tests using pytest.
- Git feature branches and Conventional Commits.

## Current Project Scope

The application currently provides manual, CLI-driven product tracking and historical price analysis.

It does not currently provide:
- Scheduled automatic price checks.
- Email or notification alerts.
- A graphical user interface.
- A hosted web dashboard.

These can be considered future enhancements.

## Future Improvements

1. Scheduled product price monitoring.
2. Email or messaging notifications when prices decrease.
3. Support for additional e-commerce websites.
4. REST API using FastAPI.
5. Web dashboard for price visualization.
6. Docker-based deployment.
7. Configuration for per-product monitoring intervals.

## License and Usage Disclaimer

This project is developed for **educational purposes only**, to demonstrate Python programming, web scraping, database management, automation, and software engineering concepts.

- The project is intended for learning, experimentation, and personal portfolio development.
- It is not intended for commercial use.
- Users are responsible for ensuring that their scraping activities comply with the target website's terms of service, robots.txt policies, and applicable laws.
- Product information and prices collected through this application are for demonstration purposes only.




GitHub: [Alinps](https://github.com/Alinps)