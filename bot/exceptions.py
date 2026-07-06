"""
Custom exceptions module for the Binance Futures Trading Bot.
"""

class TradingBotError(Exception):
    """Base exception class for all trading bot errors."""
    pass


class ValidationError(TradingBotError):
    """Raised when validation of input parameters (symbol, side, quantity, price) fails."""
    pass


class ConfigurationError(TradingBotError):
    """Raised when environment configuration or credentials are missing or invalid."""
    pass


class APIRequestError(TradingBotError):
    """Raised when an API request to Binance Futures Testnet fails or returns an error."""
    pass
