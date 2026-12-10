
from decimal import Decimal

import pytest

from product_price_tracker.services.price_comparison import (
    compare_prices,
)


def test_price_decreased():
    result = compare_prices(
        Decimal("51.77"),
        Decimal("49.99"),
    )

    assert result.status == "decreased"
    assert result.difference == Decimal("-1.78")
    assert result.percentage_change is not None
    assert result.percentage_change < 0


def test_price_increased():
    result = compare_prices(
        Decimal("49.99"),
        Decimal("51.77"),
    )

    assert result.status == "increased"
    assert result.difference == Decimal("1.78")
    assert result.percentage_change is not None
    assert result.percentage_change > 0


def test_price_unchanged():
    result = compare_prices(
        Decimal("51.77"),
        Decimal("51.77"),
    )

    assert result.status == "unchanged"
    assert result.difference == Decimal("0")
    assert result.percentage_change == Decimal("0")


def test_first_price_observation():
    result = compare_prices(
        None,
        Decimal("51.77"),
    )

    assert result.status == "first_observation"
    assert result.previous_price is None
    assert result.difference is None
    assert result.percentage_change is None


def test_previous_price_zero():
    result = compare_prices(
        Decimal("0"),
        Decimal("10.00"),
    )

    assert result.status == "increased"
    assert result.percentage_change is None


@pytest.mark.parametrize(
    "invalid_price",
    [
        Decimal("-10.00"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_invalid_current_price(invalid_price):
    with pytest.raises(ValueError):
        compare_prices(
            Decimal("20.00"),
            invalid_price,
        )


@pytest.mark.parametrize(
    "invalid_price",
    [
        Decimal("-10.00"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_invalid_previous_price(invalid_price):
    with pytest.raises(ValueError):
        compare_prices(
            invalid_price,
            Decimal("20.00"),
        )


def test_string_price_input():
    result = compare_prices(
        "51.77",
        "49.99",
    )

    assert result.status == "decreased"
    assert result.difference == Decimal("-1.78")
