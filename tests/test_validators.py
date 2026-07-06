"""
Unit tests for the validators module.
"""

import pytest
from bot.exceptions import ValidationError
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
)


def test_validate_symbol_valid():
    """Tests valid symbol inputs."""
    assert validate_symbol("BTCUSDT") == "BTCUSDT"
    assert validate_symbol("btcusdt") == "BTCUSDT"  # Lowercase conversion
    assert validate_symbol("  ETHUSDT  ") == "ETHUSDT"  # Whitespace trimming


def test_validate_symbol_invalid():
    """Tests invalid symbol inputs raise ValidationError."""
    with pytest.raises(ValidationError, match="not supported"):
        validate_symbol("INVALID")
        
    with pytest.raises(ValidationError, match="must be a non-empty string"):
        validate_symbol("")
        
    with pytest.raises(ValidationError, match="must be a non-empty string"):
        validate_symbol(None)  # type: ignore


def test_validate_side_valid():
    """Tests valid sides."""
    assert validate_side("BUY") == "BUY"
    assert validate_side("sell") == "SELL"


def test_validate_side_invalid():
    """Tests invalid sides raise ValidationError."""
    with pytest.raises(ValidationError, match="Side 'INVALID' is invalid"):
        validate_side("INVALID")
        
    with pytest.raises(ValidationError, match="must be a non-empty string"):
        validate_side("")


def test_validate_order_type_valid():
    """Tests valid order types."""
    assert validate_order_type("MARKET") == "MARKET"
    assert validate_order_type("limit") == "LIMIT"


def test_validate_order_type_invalid():
    """Tests invalid order types raise ValidationError."""
    with pytest.raises(ValidationError, match="Order type 'INVALID' is invalid"):
        validate_order_type("INVALID")
        
    with pytest.raises(ValidationError, match="must be a non-empty string"):
        validate_order_type("")


def test_validate_quantity_valid():
    """Tests valid quantities."""
    assert validate_quantity(0.001) == 0.001
    assert validate_quantity("0.5") == 0.5


def test_validate_quantity_invalid():
    """Tests invalid quantities raise ValidationError."""
    with pytest.raises(ValidationError, match="must be greater than zero"):
        validate_quantity(0)
        
    with pytest.raises(ValidationError, match="must be greater than zero"):
        validate_quantity(-1.5)
        
    with pytest.raises(ValidationError, match="must be a valid number"):
        validate_quantity("abc")


def test_validate_price_limit():
    """Tests price validation specifically for LIMIT orders."""
    assert validate_price(105000, "LIMIT") == 105000.0
    assert validate_price("105000.5", "LIMIT") == 105000.5
    
    with pytest.raises(ValidationError, match="Price is required for LIMIT orders"):
        validate_price(None, "LIMIT")
        
    with pytest.raises(ValidationError, match="must be greater than zero"):
        validate_price(0, "LIMIT")
        
    with pytest.raises(ValidationError, match="must be greater than zero"):
        validate_price(-100, "LIMIT")
        
    with pytest.raises(ValidationError, match="must be a valid number"):
        validate_price("abc", "LIMIT")


def test_validate_price_market():
    """Tests price validation specifically for MARKET orders."""
    assert validate_price(None, "MARKET") is None
    
    with pytest.raises(ValidationError, match="Price should not be specified for MARKET orders"):
        validate_price(105000, "MARKET")
