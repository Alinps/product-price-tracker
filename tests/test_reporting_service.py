
from decimal import Decimal

from product_price_tracker.services.price_analytics_service import (
    PriceAnalysis,
)
from product_price_tracker.services.reporting_service import (
    ReportingService,
)


def create_analysis(
    percentage_change=Decimal("-25.00"),
):
    """Create a sample price analysis."""
    return PriceAnalysis(
        product_id=1,
        currency="GBP",
        first_price=Decimal("100.00"),
        latest_price=Decimal("75.00"),
        minimum_price=Decimal("75.00"),
        maximum_price=Decimal("110.00"),
        average_price=Decimal("95.00"),
        price_change=Decimal("-25.00"),
        percentage_change=percentage_change,
        observation_count=4,
    )


def test_generate_product_report():
    service = ReportingService()

    report = service.generate_product_report(
        create_analysis()
    )

    assert "PRODUCT PRICE REPORT" in report
    assert "Product ID:          1" in report
    assert "First Price:" in report
    assert "£100.00" in report
    assert "£75.00" in report
    assert "-25.00%" in report
    assert "Observations:        4" in report


def test_generate_product_report_without_history():
    service = ReportingService()

    report = service.generate_product_report(None)

    assert "PRODUCT PRICE REPORT" in report
    assert "No price history available" in report


def test_generate_product_report_with_zero_initial_price():
    service = ReportingService()

    report = service.generate_product_report(
        create_analysis(percentage_change=None)
    )

    assert "Percentage Change:   N/A" in report


def test_generate_price_reduction_report():
    service = ReportingService()

    analyses = [
        create_analysis(),
        PriceAnalysis(
            product_id=2,
            currency="GBP",
            first_price=Decimal("80.00"),
            latest_price=Decimal("60.00"),
            minimum_price=Decimal("60.00"),
            maximum_price=Decimal("80.00"),
            average_price=Decimal("70.00"),
            price_change=Decimal("-20.00"),
            percentage_change=Decimal("-25.00"),
            observation_count=3,
        ),
    ]

    report = service.generate_price_reduction_report(analyses)

    assert "PRODUCT PRICE REDUCTION REPORT" in report
    assert "Price Reduction:    £25.00" in report
    assert "Price Reduction:    £20.00" in report
    assert "Total Products with Price Reductions: 2" in report


def test_generate_price_reduction_report_without_reductions():
    service = ReportingService()

    report = service.generate_price_reduction_report([])

    assert "No products with price reductions found." in report
    assert "Total Products with Price Reductions: 0" in report


def test_currency_symbol_formatting():
    service = ReportingService()

    assert service._get_currency_symbol("GBP") == "£"
    assert service._get_currency_symbol("USD") == "$"
    assert service._get_currency_symbol("EUR") == "€"
    assert service._get_currency_symbol("INR") == "₹"


def test_unknown_currency_uses_currency_code():
    service = ReportingService()

    assert service._get_currency_symbol("XYZ") == "XYZ "
