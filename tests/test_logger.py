import logging

from product_price_tracker.utils.logger import setup_logger


def test_setup_logger_creates_log_file(tmp_path):
    log_file = tmp_path / "logs" / "app.log"

    setup_logger(log_file)

    logger = logging.getLogger("test_logger")
    logger.info("Testing application logging")

    for handler in logging.getLogger().handlers:
        handler.flush()

    assert log_file.exists()
    assert "Testing application logging" in log_file.read_text(
        encoding="utf-8"
    )