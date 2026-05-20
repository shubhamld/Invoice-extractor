from currency_converter import CurrencyConverter
from app.logger import logger

_converter = CurrencyConverter()

def convert_to_dollars(amount: float, currency: str) -> float:
    """Convert a monetary amount from any currency to USD. Call this when invoice currency is not USD"""
    logger.info(f"Agent calling tool: convert_to_dollars, for currency {currency} and amount {amount}")
    if currency.upper() == "USD":
        return round(amount, 2)
    return round(_converter.convert(amount, currency.upper(), "USD"), 2)