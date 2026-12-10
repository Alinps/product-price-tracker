
import os
from pathlib import Path


# Project root directory.
BASE_DIR = Path(__file__).resolve().parents[2]

# Application directories.
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"

# Database configuration.
DEFAULT_DATABASE_PATH = DATA_DIR / "product_prices.db"

DATABASE_PATH = Path(
    os.getenv(
        "PRODUCT_PRICE_TRACKER_DB",
        str(DEFAULT_DATABASE_PATH),
    )
)

LOG_FILE = LOG_DIR / "app.log"