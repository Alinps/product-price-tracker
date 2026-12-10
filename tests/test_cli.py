
from decimal import Decimal
from types import SimpleNamespace

import pytest

from product_price_tracker.main import create_application
from product_price_tracker.cli import run_cli


@pytest.fixture
def application():
    """Create an application using an in-memory database."""
    app = create_application(":memory:")

    yield app

    app.close()


@pytest.fixture
def captured_output():
    """Collect CLI output for assertions."""
    messages = []

    def output_fn(message):
        messages.append(message)

    return messages, output_fn


def make_input(values):
    """Create a deterministic input function."""
    iterator = iter(values)

    return lambda prompt: next(iterator)


def test_cli_exits_successfully(
    application,
    captured_output,
):
    messages, output_fn = captured_output

    run_cli(
        application,
        input_fn=make_input(["5"]),
        output_fn=output_fn,
    )

    assert any("Thank you" in message for message in messages)


def test_cli_handles_invalid_menu_option(
    application,
    captured_output,
):
    messages, output_fn = captured_output

    run_cli(
        application,
        input_fn=make_input(["9", "5"]),
        output_fn=output_fn,
    )

    assert any("Invalid option" in message for message in messages)


def test_cli_lists_registered_products(
    application,
    captured_output,
):
    messages, output_fn = captured_output

    application.product_repository.add_product(
        product_url="https://books.toscrape.com/test.html",
        product_name="Test Product",
    )

    run_cli(
        application,
        input_fn=make_input(["4", "5"]),
        output_fn=output_fn,
    )

    assert any("REGISTERED PRODUCTS" in message for message in messages)
    assert any("Test Product" in message for message in messages)


def test_cli_displays_individual_product_report(
    application,
    captured_output,
):
    messages, output_fn = captured_output

    product_id = application.product_repository.add_product(
        product_url="https://books.toscrape.com/test.html",
        product_name="Test Product",
    )

    application.price_history_repository.add_price_record(
        product_id=product_id,
        price_amount=Decimal("100.00"),
        currency="GBP",
    )

    application.price_history_repository.add_price_record(
        product_id=product_id,
        price_amount=Decimal("80.00"),
        currency="GBP",
    )

    run_cli(
        application,
        input_fn=make_input(["2", str(product_id), "5"]),
        output_fn=output_fn,
    )

    assert any("PRODUCT PRICE REPORT" in message for message in messages)
    assert any("£100.00" in message for message in messages)
    assert any("£80.00" in message for message in messages)


def test_cli_displays_price_reduction_report(
    application,
    captured_output,
):
    messages, output_fn = captured_output

    product_id = application.product_repository.add_product(
        product_url="https://books.toscrape.com/test.html",
        product_name="Test Product",
    )

    application.price_history_repository.add_price_record(
        product_id=product_id,
        price_amount=Decimal("100.00"),
        currency="GBP",
    )

    application.price_history_repository.add_price_record(
        product_id=product_id,
        price_amount=Decimal("70.00"),
        currency="GBP",
    )

    run_cli(
        application,
        input_fn=make_input(["3", "5"]),
        output_fn=output_fn,
    )

    assert any(
        "PRODUCT PRICE REDUCTION REPORT" in message
        for message in messages
    )
    assert any("£30.00" in message for message in messages)


def test_cli_tracks_product_without_real_http_request(
    application,
    captured_output,
    monkeypatch,
):
    messages, output_fn = captured_output

    fake_result = SimpleNamespace(
        product_id=1,
        product_name="Test Product",
        current_price=Decimal("51.77"),
        currency="GBP",
        comparison=SimpleNamespace(
            status="first_observation",
        ),
    )

    monkeypatch.setattr(
        application.monitoring_service,
        "track_product",
        lambda product_url: fake_result,
    )

    run_cli(
        application,
        input_fn=make_input([
            "1",
            "https://books.toscrape.com/test.html",
            "5",
        ]),
        output_fn=output_fn,
    )

    assert any("Product tracked successfully" in message for message in messages)
    assert any("Test Product" in message for message in messages)
    assert any("51.77 GBP" in message for message in messages)


def test_cli_handles_invalid_product_id(
    application,
    captured_output,
):
    messages, output_fn = captured_output

    run_cli(
        application,
        input_fn=make_input(["2", "invalid", "5"]),
        output_fn=output_fn,
    )

    assert any("Invalid product ID" in message for message in messages)


def test_cli_handles_nonexistent_product(
    application,
    captured_output,
):
    messages, output_fn = captured_output

    run_cli(
        application,
        input_fn=make_input(["2", "999", "5"]),
        output_fn=output_fn,
    )

    assert any("No product found" in message for message in messages)
