# Product Price Tracker – Architecture

## 1. Overview

Product Price Tracker follows a layered application architecture.

The application separates user interaction, business logic, data access, and infrastructure responsibilities.

## 2. Architectural Layers

### Presentation Layer

**Module:** `cli.py`

Responsibilities:

- Display the interactive menu.
- Collect user input.
- Invoke application services.
- Display tracking results and reports.
- Handle recoverable operational errors.

The CLI does not directly implement scraping or database queries.

### Application Bootstrap Layer

**Module:** `main.py`

Responsibilities:

- Configure application logging.
- Initialize the database.
- Construct repositories and services.
- Inject dependencies into application components.
- Start the CLI.
- Close application resources during shutdown.

`ApplicationServices` acts as a container for initialized application dependencies.

### Service Layer

**Directory:** `services/`

Contains the application's business logic.

| Module | Responsibility |
|---|---|
| `scraper.py` | Retrieve and extract product information |
| `product_monitoring_service.py` | Coordinate scraping, product registration and price tracking |
| `price_tracking_service.py` | Record price observations |
| `price_comparison.py` | Compare price observations |
| `price_analytics_service.py` | Analyze historical price data |
| `reporting_service.py` | Format price analysis reports |

### Data Access Layer

**Directory:** `database/`

Responsible for database connectivity, schema initialization, and persistence.

| Module | Responsibility |
|---|---|
| `db_connection.py` | Create SQLite connections |
| `db_schema.py` | Initialize database tables and constraints |
| `product_repository.py` | Manage product records |
| `price_history_repository.py` | Manage historical price records |

Repository classes isolate SQL operations from business logic.

### Utility Layer

**Directory:** `utils/`

Contains reusable functionality.

| Module | Responsibility |
|---|---|
| `logger.py` | Configure centralized application logging |
| `price_parser.py` | Parse product prices and currencies |

### Configuration Layer

**Module:** `config.py`

Contains application configuration, including:

- Base project directory.
- Database directory and path.
- Log directory and file path.
- Environment-based database path override.

## 3. Application Execution Flow

### Product Tracking

1. User selects the tracking option in the CLI.
2. CLI collects a product URL.
3. `ProductMonitoringService` invokes the scraper.
4. Scraper retrieves product information.
5. `price_parser` extracts the price and currency.
6. `ProductRepository` registers or retrieves the product.
7. `PriceTrackingService` records the price observation.
8. `PriceComparison` determines the price movement.
9. CLI displays the tracking result.

### Price Reporting

1. User selects an individual product report.
2. CLI validates the product ID.
3. ProductRepository retrieves product information.
4. PriceAnalyticsService retrieves historical observations.
5. Analytics calculations are performed.
6. ReportingService formats the result.
7. CLI displays the report.

### Price Reduction Reporting

1. User selects the price reduction report.
2. PriceAnalyticsService analyzes registered products.
3. Products with price reductions are selected.
4. Results are ordered by reduction magnitude.
5. ReportingService generates the formatted report.
6. CLI displays the results.

## 4. Database Relationships

The application uses two primary tables.

```text
+----------------------+
|       products       |
+----------------------+
| id (PK)              |
| product_name         |
| product_url          |
| created_at           |
+----------------------+
           |
           | One-to-Many
           |
           v
+----------------------+
|     price_history    |
+----------------------+
| id (PK)              |
| product_id (FK)      |
| price_amount         |
| currency             |
| availability         |
| recorded_at          |
+----------------------+
```

One product can have multiple historical price observations.

The foreign key maintains referential integrity between the tables.

## 5. Dependency Injection

Dependencies are constructed centrally in `main.py`.

The general dependency flow is:

```text
SQLite Connection
       |
       +---- ProductRepository
       |
       +---- PriceHistoryRepository
                    |
                    v
           PriceTrackingService
                    |
                    v
         ProductMonitoringService

PriceHistoryRepository
       |
       +---- PriceAnalyticsService
                    |
                    v
              ReportingService
```

The CLI receives the initialized `ApplicationServices` object and uses its services and repositories.

This reduces unnecessary coupling between the presentation layer and infrastructure implementation.

## 6. Error Handling

Expected operational failures are handled at the appropriate application boundary.

Examples:

- Invalid user input.
- Network errors.
- HTTP errors.
- Product extraction failures.
- Price parsing failures.
- SQLite errors.

Unexpected application failures are logged with traceback information at the application entry point.

Database connections are closed during application shutdown.

## 7. Logging

Logging is configured centrally through `utils/logger.py`.

The application uses:

- Console logging.
- Rotating file logging.
- Timestamped log records.
- Log severity levels.

Default log location:

```text
logs/app.log
```

## 8. Design Principles

The architecture uses the following principles:

- **Single Responsibility Principle:** Modules have focused responsibilities.
- **Separation of Concerns:** CLI, services, repositories, and infrastructure are separated.
- **Dependency Injection:** Dependencies are constructed centrally and passed to consumers.
- **DRY:** Reusable parsing, logging, and repository operations avoid duplication.
- **KISS:** The implementation uses a straightforward layered structure without unnecessary abstractions.

## 9. Future Architectural Extensions

Potential extensions include:

- A scheduler for periodic price checks.
- A notification service for price reduction alerts.
- A FastAPI interface.
- A web dashboard.
- Additional scraper implementations for different websites.

These extensions can be introduced without placing business logic directly into the CLI.