"""
Validation module for trading bot inputs.
"""

import logging
from bot.exceptions import ValidationError

logger = logging.getLogger("validators")

# Supported USDT-M pairs on Binance Futures Testnet
SUPPORTED_SYMBOLS = {
    "BTCUSDT",
    "ETHUSDT",
    "SOLUSDT",
    "BNBUSDT",
    "ADAUSDT",
    "XRPUSDT",
    "LTCUSDT",
    "DOGEUSDT"
}


def validate_symbol(symbol: str) -> str:
    """
    Validates that the symbol is supported.
    
    Args:
        symbol: The trading symbol (e.g. 'BTCUSDT')
        
    Returns:
        str: The uppercase, cleaned symbol
        
    Raises:
        ValidationError: If symbol is invalid or unsupported.
    """
    if not isinstance(symbol, str) or not symbol.strip():
        msg = "Symbol must be a non-empty string."
        logger.error(msg)
        raise ValidationError(msg)
        
    cleaned_symbol = symbol.strip().upper()
    if cleaned_symbol not in SUPPORTED_SYMBOLS:
        msg = f"Symbol '{cleaned_symbol}' is not supported. Supported: {', '.join(sorted(SUPPORTED_SYMBOLS))}"
        logger.error(msg)
        raise ValidationError(msg)
        
    return cleaned_symbol


def validate_side(side: str) -> str:
    """
    Validates that the side is BUY or SELL.
    
    Args:
        side: The order side (e.g. 'BUY', 'SELL')
        
    Returns:
        str: The uppercase side
        
    Raises:
        ValidationError: If side is invalid.
    """
    if not isinstance(side, str) or not side.strip():
        msg = "Side must be a non-empty string."
        logger.error(msg)
        raise ValidationError(msg)
        
    cleaned_side = side.strip().upper()
    if cleaned_side not in {"BUY", "SELL"}:
        msg = f"Side '{cleaned_side}' is invalid. Side must be BUY or SELL."
        logger.error(msg)
        raise ValidationError(msg)
        
    return cleaned_side


def validate_order_type(order_type: str) -> str:
    """
    Validates that the order type is MARKET or LIMIT.
    
    Args:
        order_type: The order type (e.g. 'MARKET', 'LIMIT')
        
    Returns:
        str: The uppercase order type
        
    Raises:
        ValidationError: If order type is invalid.
    """
    if not isinstance(order_type, str) or not order_type.strip():
        msg = "Order type must be a non-empty string."
        logger.error(msg)
        raise ValidationError(msg)
        
    cleaned_type = order_type.strip().upper()
    if cleaned_type not in {"MARKET", "LIMIT"}:
        msg = f"Order type '{cleaned_type}' is invalid. Must be MARKET or LIMIT."
        logger.error(msg)
        raise ValidationError(msg)
        
    return cleaned_type


def validate_quantity(qty: float) -> float:
    """
    Validates that the quantity is greater than zero.
    
    Args:
        qty: The order quantity
        
    Returns:
        float: The validated quantity
        
    Raises:
        ValidationError: If quantity is <= 0.
    """
    try:
        float_qty = float(qty)
    except (ValueError, TypeError):
        msg = "Quantity must be a valid number."
        logger.error(msg)
        raise ValidationError(msg)
        
    if float_qty <= 0:
        msg = "Quantity must be greater than zero."
        logger.error(msg)
        raise ValidationError(msg)
        
    return float_qty


def validate_price(price: float | None, order_type: str) -> float | None:
    """
    Validates the price parameter based on order type.
    
    Args:
        price: The limit price (required for LIMIT)
        order_type: The validated order type (MARKET or LIMIT)
        
    Returns:
        float | None: The validated price or None
        
    Raises:
        ValidationError: If price validation fails.
    """
    if order_type.upper() == "LIMIT":
        if price is None:
            msg = "Price is required for LIMIT orders."
            logger.error(msg)
            raise ValidationError(msg)
        try:
            float_price = float(price)
        except (ValueError, TypeError):
            msg = "Price must be a valid number."
            logger.error(msg)
            raise ValidationError(msg)
            
        if float_price <= 0:
            msg = "Price must be greater than zero."
            logger.error(msg)
            raise ValidationError(msg)
            
        return float_price
    else:
        # For MARKET orders, price should be None
        if price is not None:
            msg = "Price should not be specified for MARKET orders."
            logger.error(msg)
            raise ValidationError(msg)
        return None
