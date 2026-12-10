
from product_price_tracker.services.price_analytics_service import (
    PriceAnalysis,
)


class ReportingService:
    """Generate readable reports from product price analytics."""

    def generate_product_report(self,analysis: PriceAnalysis | None,) -> str:
        """
        Generate a report for an individual product.

        Args:
            analysis: Product price analysis.

        Returns:
            Formatted product price report.
        """
        if analysis is None:
            return (
                "\n"
                "========================================\n"
                "         PRODUCT PRICE REPORT\n"
                "========================================\n"
                "No price history available for this product.\n"
                "========================================"
            )

        currency_symbol = self._get_currency_symbol(
            analysis.currency
        )

        percentage_change = (
            "N/A"
            if analysis.percentage_change is None
            else f"{analysis.percentage_change:+.2f}%"
        )

        return "\n".join([
            "",
            "========================================",
            "         PRODUCT PRICE REPORT",
            "========================================",
            f"Product ID:          {analysis.product_id}",
            f"Currency:            {analysis.currency}",
            f"First Price:         {currency_symbol}{analysis.first_price:.2f}",
            f"Latest Price:        {currency_symbol}{analysis.latest_price:.2f}",
            f"Minimum Price:       {currency_symbol}{analysis.minimum_price:.2f}",
            f"Maximum Price:       {currency_symbol}{analysis.maximum_price:.2f}",
            f"Average Price:       {currency_symbol}{analysis.average_price:.2f}",
            f"Price Change:        {currency_symbol}{analysis.price_change:+.2f}",
            f"Percentage Change:   {percentage_change}",
            f"Observations:        {analysis.observation_count}",
            "========================================",
        ])

    def generate_price_reduction_report(self,analyses: list[PriceAnalysis],) -> str:
        """
        Generate a report containing products with reduced prices.

        Args:
            analyses: List of product price analyses.

        Returns:
            Formatted price reduction report.
        """
        report_lines = [
            "",
            "==================================================",
            "          PRODUCT PRICE REDUCTION REPORT",
            "==================================================",
        ]

        if not analyses:
            report_lines.append("No products with price reductions found.")
        else:
            for analysis in analyses:
                currency_symbol = self._get_currency_symbol(analysis.currency)

                percentage_change = (
                    "N/A"
                    if analysis.percentage_change is None
                    else f"{analysis.percentage_change:+.2f}%"
                )

                report_lines.extend([
                    "",
                    f"Product ID: {analysis.product_id}",
                    f"First Price:        {currency_symbol}{analysis.first_price:.2f}",
                    f"Latest Price:       {currency_symbol}{analysis.latest_price:.2f}",
                    f"Price Reduction:    {currency_symbol}{abs(analysis.price_change):.2f}",
                    f"Percentage Change:  {percentage_change}",
                    f"Observations:       {analysis.observation_count}",
                    "--------------------------------------------------",
                ])

        report_lines.extend([
            "",
            f"Total Products with Price Reductions: {len(analyses)}",
            "==================================================",
        ])

        return "\n".join(report_lines)

    @staticmethod
    def _get_currency_symbol(currency: str) -> str:
        """Return a display symbol for a supported currency."""
        currency_symbols = {
            "GBP": "£",
            "USD": "$",
            "EUR": "€",
            "INR": "₹",
        }

        return currency_symbols.get(currency.upper(), f"{currency} ")
