
import re
from decimal import Decimal, InvalidOperation


PRICE_PATTERN = re.compile(
    r"^£\s*(\d+(?:,\d{3})*(?:\.\d{1,2})?)$"
)

CURRENCY_CODE = "GBP"


def parse_price(price_text: str) -> tuple[Decimal, str]:
    """Convert a GBP price string into an amount and currency code."""

    if not isinstance(price_text, str) or not price_text.strip():
        raise ValueError("Price cannot be empty.")

    normalized_price = price_text.strip()
    match = PRICE_PATTERN.fullmatch(normalized_price)

    if match is None:
        raise ValueError(
            f"Unsupported price format: {price_text!r}"
        )

    amount_text = match.group(1).replace(",", "")

    try:
        amount = Decimal(amount_text)
    except InvalidOperation as exc:
        raise ValueError("Invalid price amount.") from exc

    if not amount.is_finite() or amount < 0:
        raise ValueError("Price must be finite and non-negative.")

    return amount, CURRENCY_CODE
