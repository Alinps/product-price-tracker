
from bs4 import BeautifulSoup


html = """
<html>
    <head>
        <title>Book Store</title>
    </head>

    <body>
        <h1>A Light in the Attic</h1>

        <p class="price_color">£51.77</p>

        <p class="instock availability">
            In stock (22 available)
        </p>

        <a href="product.html">
            View Product
        </a>
    </body>
</html>
"""

soup = BeautifulSoup(
    html,
    "html.parser"
)

# Extract product name
name = soup.select_one("h1")

# Extract product price
price = soup.select_one("p.price_color")

# Extract availability
availability = soup.select_one(
    "p.instock.availability"
)

# Extract link
link = soup.select_one("a")

print("Product:", name.get_text(strip=True))
print("Price:", price.get_text(strip=True))
print(
    "Availability:",
    availability.get_text(strip=True)
)
print("Product Link:", link.get("href"))
