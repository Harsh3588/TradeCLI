"""
Orders module containing business logic for placing Market and Limit orders.
"""

from typing import Any, Dict
from bot.client import BinanceFuturesClient


def place_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float
) -> Dict[str, Any]:
    """
    Prepares and places a Market order.
    
    Args:
        client: The BinanceFuturesClient instance
        symbol: Trading pair (e.g. 'BTCUSDT')
        side: 'BUY' or 'SELL'
        quantity: The quantity to buy/sell
        
    Returns:
        Dict[str, Any]: A normalized dictionary with order request and response details.
    """
    # Execute the market order via client
    response = client.execute_futures_order(
        symbol=symbol,
        side=side,
        order_type="MARKET",
        quantity=quantity
    )
    
    # Format and normalize response
    return _normalize_order_result(response, request_type="MARKET", request_qty=quantity)


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float
) -> Dict[str, Any]:
    """
    Prepares and places a Limit order.
    
    Args:
        client: The BinanceFuturesClient instance
        symbol: Trading pair (e.g. 'BTCUSDT')
        side: 'BUY' or 'SELL'
        quantity: The quantity to buy/sell
        price: The limit price to trade at
        
    Returns:
        Dict[str, Any]: A normalized dictionary with order request and response details.
    """
    # Execute the limit order via client
    response = client.execute_futures_order(
        symbol=symbol,
        side=side,
        order_type="LIMIT",
        quantity=quantity,
        price=price
    )
    
    # Format and normalize response
    return _normalize_order_result(response, request_type="LIMIT", request_qty=quantity, request_price=price)


def _normalize_order_result(
    response: Dict[str, Any],
    request_type: str,
    request_qty: float,
    request_price: float | None = None
) -> Dict[str, Any]:
    """
    Normalizes the raw Binance Futures API response into a standard format.
    """
    # Extract values from API response with fallback options
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "N/A")
    symbol = response.get("symbol", "N/A")
    side = response.get("side", "N/A")
    
    # Executed quantity can be in executedQty or origQty
    executed_qty = response.get("executedQty", response.get("origQty", str(request_qty)))
    
    # Average price from response, fallback to response price, then to target price, then "0.0"
    avg_price = response.get("avgPrice")
    if not avg_price or float(avg_price) == 0.0:
        avg_price = response.get("price", "0.0")
        
    if float(avg_price) == 0.0 and request_price is not None:
        avg_price = str(request_price)

    return {
        "request": {
            "symbol": symbol if symbol != "N/A" else response.get("symbol", ""),
            "side": side if side != "N/A" else response.get("side", ""),
            "type": request_type,
            "quantity": request_qty,
            "price": request_price
        },
        "response": {
            "order_id": order_id,
            "status": status,
            "executed_qty": float(executed_qty) if executed_qty else 0.0,
            "avg_price": float(avg_price) if avg_price else 0.0,
            "raw": response
        }
    }
