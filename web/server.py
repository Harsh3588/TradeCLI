"""
FastAPI local server to expose trading bot operations and serve the dashboard UI.
"""

import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field

# Ensure trading_bot folder is on Python path to resolve imports correctly
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from bot.exceptions import ConfigurationError, ValidationError, APIRequestError
from bot.logging_config import setup_logging
from bot.config import load_config
from bot.client import BinanceFuturesClient
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    SUPPORTED_SYMBOLS,
)
from bot.orders import place_market_order, place_limit_order

# Initialize logging for the web server context
setup_logging()

app = FastAPI(
    title="Binance Futures Trading Bot API",
    description="Local web backend for executing orders on Binance Futures Testnet"
)

# Enable CORS for local cross-origin development calls if needed
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Input request model for placing orders
class OrderRequest(BaseModel):
    symbol: str = Field(..., description="Trading pair (e.g. BTCUSDT)")
    side: str = Field(..., description="Order side: BUY or SELL")
    order_type: str = Field(..., description="Order type: MARKET or LIMIT")
    quantity: float = Field(..., description="Quantity to order")
    price: Optional[float] = Field(None, description="Limit price (only for LIMIT orders)")


@app.get("/api/config")
def get_config() -> Dict[str, Any]:
    """Returns network targets and a masked API key for UI indicators."""
    try:
        api_key, _, base_url = load_config()
        masked_key = f"{api_key[:6]}...{api_key[-4:]}" if len(api_key) > 10 else "******"
        return {
            "status": "ready",
            "target": "Binance Futures Testnet (USDT-M)",
            "base_url": base_url,
            "api_key": masked_key
        }
    except ConfigurationError as e:
        return {
            "status": "error",
            "message": str(e),
            "target": "Binance Futures Testnet (USDT-M)"
        }


@app.get("/api/symbols")
def get_symbols() -> Dict[str, Any]:
    """Returns supported symbols list."""
    return {"symbols": sorted(list(SUPPORTED_SYMBOLS))}


@app.post("/api/order")
def place_order(order: OrderRequest) -> Dict[str, Any]:
    """Validates inputs and executes the market or limit order."""
    # 1. Configuration Check
    try:
        api_key, api_secret, base_url = load_config()
    except ConfigurationError as e:
        raise HTTPException(status_code=500, detail=f"Configuration Error: {str(e)}")

    # 2. Input Validations
    try:
        symbol = validate_symbol(order.symbol)
        side = validate_side(order.side)
        order_type = validate_order_type(order.order_type)
        qty = validate_quantity(order.quantity)
        price = validate_price(order.price, order_type)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 3. Connect Client and Place Order
    try:
        client = BinanceFuturesClient(api_key, api_secret, base_url)
        
        if order_type == "MARKET":
            result = place_market_order(client, symbol, side, qty)
        else:
            # Price was validated to be non-null for Limit orders
            assert price is not None
            result = place_limit_order(client, symbol, side, qty, price)
            
        return result
    except APIRequestError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected Execution Error: {str(e)}")


@app.get("/api/logs")
def get_logs(lines: int = 40) -> Dict[str, Any]:
    """Reads the latest N lines from logs/trading_bot.log to display in terminal panel."""
    log_path = project_root / "logs" / "trading_bot.log"
    if not log_path.exists():
        return {"logs": ["Log file has not been created yet."]}
        
    try:
        with open(log_path, "r", encoding="utf-8") as f:
            all_lines = f.readlines()
            latest_lines = [line.strip() for line in all_lines[-lines:] if line.strip()]
            return {"logs": latest_lines}
    except Exception as e:
        return {"logs": [f"Failed to read logs: {str(e)}"]}


# Mount static frontend assets to be served at the root domain '/'
static_dir = Path(__file__).resolve().parent / "static"
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    # Load settings to log startup status
    try:
        _, _, burl = load_config()
        print(f"Starting server... Connected to Testnet Config.")
    except Exception:
        print(f"WARNING: Starting server without active API credentials (.env). Add them to place orders.")
        
    # Start server locally on port 8000 (excluding logs/ files from reloading)
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True, reload_excludes=["*.log", "logs/*"])
