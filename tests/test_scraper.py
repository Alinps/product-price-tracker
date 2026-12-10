
import requests
import pytest

from product_price_tracker.services.scraper import (
    fetch_webpage,
    extract_product_information,
    scrape_product,
    ProductExtractionError,
    validate_product_url,
)




def test_fetch_webpage_success(monkeypatch):
    class MockResponse:
        text = "<html><body>Hello</body></html>"
        apparent_encoding = "utf-8"
        encoding = None

        def raise_for_status(self):
            pass

    def mock_get(*args, **kwargs):
        assert kwargs["timeout"] == 10
        assert "User-Agent" in kwargs["headers"]

        return MockResponse()

    monkeypatch.setattr(
        requests,
        "get",
        mock_get,
    )

    html = fetch_webpage(
        "https://books.toscrape.com/"
    )

    assert html == "<html><body>Hello</body></html>"


    

def test_fetch_webpage_http_error(monkeypatch):
    def mock_get(*args, **kwargs):
        response = requests.Response()
        response.status_code = 404

        return response

    monkeypatch.setattr(
        requests,
        "get",
        mock_get,
    )

    with pytest.raises(requests.HTTPError):
        fetch_webpage(
            "https://books.toscrape.com/invalid"
        )


def test_fetch_webpage_connection_error(monkeypatch):
    def mock_get(*args, **kwargs):
        raise requests.ConnectionError(
            "Connection failed"
        )

    monkeypatch.setattr(
        requests,
        "get",
        mock_get,
    )

    with pytest.raises(requests.ConnectionError):
        fetch_webpage(
            "https://books.toscrape.com/"
        )







SAMPLE_HTML = """
<html>
    <body>
        <h1>A Light in the Attic</h1>

        <p class="price_color">£51.77</p>

        <p class="instock availability">
            <i class="icon-ok"></i>
            In stock (22 available)
        </p>
    </body>
</html>
"""


def test_extract_product_information():
    product_url = (
        "https://books.toscrape.com/"
        "catalogue/a-light-in-the-attic_1000/index.html"
    )

    result = extract_product_information(
        SAMPLE_HTML,
        product_url,
    )

    assert result["product_name"] == "A Light in the Attic"
    assert result["price"] == "£51.77"
    assert result["availability"] == "In stock (22 available)"
    assert result["product_url"] == product_url


def test_extract_product_information_missing_price():
    html = """
    <html>
        <body>
            <h1>Sample Book</h1>
            <p class="instock availability">
                In stock
            </p>
        </body>
    </html>
    """

    result = extract_product_information(
        html,
        "https://example.com/book",
    )

    assert result["product_name"] == "Sample Book"
    assert result["price"] is None
    assert result["availability"] == "In stock"


def test_extract_product_information_missing_elements():
    html = "<html><body></body></html>"

    with pytest.raises(
        ProductExtractionError,
        match="Product name",
    ):
        extract_product_information(
            html,
            "https://example.com/book",
        )







def test_scrape_product_success(monkeypatch):
    product_url = "https://example.com/book"

    html = """
    <html>
        <body>
            <h1>Sample Book</h1>
            <p class="price_color">£25.50</p>
            <p class="instock availability">
                In stock (10 available)
            </p>
        </body>
    </html>
    """

    def mock_fetch_webpage(url):
        assert url == product_url
        return html

    monkeypatch.setattr(
        "product_price_tracker.services.scraper.fetch_webpage",
        mock_fetch_webpage,
    )

    result = scrape_product(product_url)

    assert result["product_name"] == "Sample Book"
    assert result["price"] == "£25.50"
    assert result["availability"] == "In stock (10 available)"
    assert result["product_url"] == product_url


def test_scrape_product_fetch_failure(monkeypatch):
    import requests

    def mock_fetch_webpage(url):
        raise requests.ConnectionError(
            "Connection failed"
        )

    monkeypatch.setattr(
        "product_price_tracker.services.scraper.fetch_webpage",
        mock_fetch_webpage,
    )

    with pytest.raises(requests.ConnectionError):
        scrape_product("https://example.com/book")







def test_extract_product_information_empty_html():
    with pytest.raises(
        ProductExtractionError,
        match="empty HTML",
    ):
        extract_product_information(
            "",
            "https://example.com/book",
        )


def test_extract_product_information_missing_name():
    html = """
    <html>
        <body>
            <p class="price_color">£25.50</p>
        </body>
    </html>
    """

    with pytest.raises(
        ProductExtractionError,
        match="Product name",
    ):
        extract_product_information(
            html,
            "https://example.com/book",
        )


def test_extract_product_information_missing_price():
    html = """
    <html>
        <body>
            <h1>Sample Book</h1>
        </body>
    </html>
    """

    with pytest.raises(
        ProductExtractionError,
        match="Product price",
    ):
        extract_product_information(
            html,
            "https://example.com/book",
        )


def test_extract_product_information_missing_availability():
    html = """
    <html>
        <body>
            <h1>Sample Book</h1>
            <p class="price_color">£25.50</p>
        </body>
    </html>
    """

    result = extract_product_information(
        html,
        "https://example.com/book",
    )

    assert result["availability"] is None


@pytest.mark.parametrize(
    "url",
    [
        "",
        "example.com/book",
        "ftp://example.com/book",
        "https:///book",
    ],
)
def test_validate_product_url_invalid(url):
    with pytest.raises(ValueError):
        validate_product_url(url)


@pytest.mark.parametrize(
    "url",
    [
        "https://books.toscrape.com/",
        "http://example.com/book",
    ],
)
def test_validate_product_url_valid(url):
    validate_product_url(url)



import requests
from unittest.mock import patch

from product_price_tracker.services.scraper import fetch_webpage


def test_fetch_webpage_handles_utf8_encoding():
    response = requests.Response()
    response.status_code = 200
    response._content = "Price: £51.77".encode("utf-8")
    response.headers["Content-Type"] = "text/html"
    response.encoding = "ISO-8859-1"

    with patch(
        "product_price_tracker.services.scraper.requests.get",
        return_value=response,
    ):
        result = fetch_webpage(
            "https://example.com/book"
        )

    assert result == "Price: £51.77"