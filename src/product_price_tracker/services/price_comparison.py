
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Literal


PriceStatus = Literal[
    "increased",
    "decreased",
    "unchanged",
    "first_observation",
]


@dataclass(frozen=True)
class PriceComparison:
    """
    Represents the result of comparing two product prices.
    """

    status: PriceStatus
    previous_price: Decimal | None
    current_price: Decimal
    difference: Decimal | None
    percentage_change: Decimal | None


def compare_prices(
    previous_price: Decimal | None,
    current_price: Decimal,
) -> PriceComparison:
    """
    Compare the current price with the previous price.

    Args:
        previous_price: Previously recorded product price.
        current_price: Newly collected product price.

    Returns:
        PriceComparison containing the comparison result.

    Raises:
        ValueError: If either supplied price is invalid or negative.
    """
    try:
        current_price = Decimal(str(current_price))

        if previous_price is not None:
            previous_price = Decimal(str(previous_price))

    except (InvalidOperation, ValueError):
        raise ValueError("Price must be a valid decimal value.") from None

    if not current_price.is_finite() or current_price < 0:
        raise ValueError(
            "Current price must be finite and non-negative."
        )

    if previous_price is not None:
        if not previous_price.is_finite() or previous_price < 0:
            raise ValueError(
                "Previous price must be finite and non-negative."
            )

    # Handle first-time price observation.
    if previous_price is None:
        return PriceComparison(
            status="first_observation",
            previous_price=None,
            current_price=current_price,
            difference=None,
            percentage_change=None,
        )

    difference = current_price - previous_price

    if difference < 0:
        status = "decreased"
    elif difference > 0:
        status = "increased"
    else:
        status = "unchanged"

    if previous_price == 0:
        percentage_change = None
    else:
        percentage_change = (
            difference / previous_price
        ) * Decimal("100")

    return PriceComparison(
        status=status,
        previous_price=previous_price,
        current_price=current_price,
        difference=difference,
        percentage_change=percentage_change,
    )
