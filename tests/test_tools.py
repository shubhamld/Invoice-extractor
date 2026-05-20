from unittest.mock import patch
from app.agent.tools import convert_to_dollars

def make_converter_mock(currency: str, amount: float):
    if(currency.upper() == "EUR"):
        return round(amount + amount * .25, 2)
    if(currency.upper() == "INR"):
        return round(amount * 100, 2)


@patch("app.agent.tools._converter")
def test_eur_to_usd_converter(mock_converter):
    mock_converter.convert.return_value = make_converter_mock("EUR", 10)
    result = convert_to_dollars(10, "EUR")
    assert result == 12.50

def test_usd_no_conversion():
    result = convert_to_dollars(10.254, "USD")
    assert result == 10.25

@patch("app.agent.tools._converter")
def test_lowercase_currency(mock_converter):
    mock_converter.convert.return_value = make_converter_mock("inr", 10)
    result = convert_to_dollars(10, "inr")
    assert result == 1000.00
    