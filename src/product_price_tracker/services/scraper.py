
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

class ProductExtractionError(Exception):
    """Raised when required product information cannot be extracted."""


DEFAULT_TIMEOUT = 10

HEADERS = {
    "User-Agent": (
        "ProductPriceTracker/0.1 "
        "(educational web scraping project)"
    )
}




def fetch_webpage(
    url: str,
    timeout: float = DEFAULT_TIMEOUT,
) -> str:
    """
    Fetch webpage HTML using an HTTP GET request.

    Args:
        url: Product webpage URL.
        timeout: Maximum time to wait for the response.

    Returns:
        HTML content as a string.

    Raises:
        requests.RequestException: If the HTTP request fails.
    """
    response = requests.get(
        url,
        headers=HEADERS,
        timeout=timeout,
    )

    response.raise_for_status()

    if response.apparent_encoding:
        response.encoding = response.apparent_encoding

    return response.text




def extract_product_information(
    html: str,
    product_url: str,
) -> dict[str, str | None]:
    """
    Extract product information from HTML.

    Raises:
        ProductExtractionError: If required product information
            cannot be extracted.
    """
    if not html or not html.strip():
        raise ProductExtractionError(
            "Received empty HTML content."
        )

    soup = BeautifulSoup(html, "html.parser")

    name_element = soup.select_one("h1")
    price_element = soup.select_one("p.price_color")
    availability_element = soup.select_one(
        "p.instock.availability"
    )

    product_name = (
        name_element.get_text(strip=True)
        if name_element
        else None
    )

    price = (
        price_element.get_text(strip=True)
        if price_element
        else None
    )

    availability = (
        availability_element.get_text(" ", strip=True)
        if availability_element
        else None
    )

    if not product_name:
        raise ProductExtractionError(
            "Product name could not be extracted."
        )

    if not price:
        raise ProductExtractionError(
            "Product price could not be extracted."
        )

    return {
        "product_name": product_name,
        "price": price,
        "availability": availability,
        "product_url": product_url,
    }




def scrape_product(
    product_url: str,
) -> dict[str, str | None]:
    """
    Fetch a product webpage and extract its information.

    Args:
        product_url: URL of the product page.

    Returns:
        Dictionary containing product information.

    Raises:
        requests.RequestException: If webpage fetching fails.
    """
    
    validate_product_url(product_url)

    html = fetch_webpage(product_url)

    product_information = extract_product_information(
        html,
        product_url,
    )

    return product_information



def validate_product_url(url: str) -> None:
    """
    Validate the basic structure of a product URL.

    Raises:
        ValueError: If the URL is invalid.
    """
    if not url or not url.strip():
        raise ValueError("Product URL cannot be empty.")

    parsed_url = urlparse(url.strip())

    if parsed_url.scheme not in {"http", "https"}:
        raise ValueError("URL must use HTTP or HTTPS.")

    if not parsed_url.netloc:
        raise ValueError("Invalid product URL.")
