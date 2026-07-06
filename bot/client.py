"""
Client wrapper for executing orders on the Binance Futures Testnet.
"""

import logging
from typing import Any, Dict
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from requests.exceptions import RequestException

from bot.exceptions import APIRequestError

logger = logging.getLogger("client")


class BinanceFuturesClient:
    """Wrapper class for interacting with the Binance Futures Testnet API."""

    def __init__(self, api_key: str, api_secret: str, base_url: str):
        """
        Initializes the Binance Futures Client.
        
        Args:
            api_key: Binance Futures Testnet API Key
            api_secret: Binance Futures Testnet API Secret
            base_url: Base URL for Binance Futures Testnet (e.g. 'https://testnet.binancefuture.com')
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")

        # Initialize python-binance Client
        # testnet=True automatically sets testnet URLs for standard endpoints
        self._client = Client(self.api_key, self.api_secret, testnet=True)
        
        # Override the Futures URL if base_url is custom to ensure we route correctly
        # python-binance default for futures testnet: https://testnet.binancefuture.com/fapi
        fapi_suffix = "/fapi"
        if fapi_suffix not in self.base_url:
            self._client.FUTURES_URL = furl = f"{self.base_url}{fapi_suffix}"
        else:
            self._client.FUTURES_URL = furl = self.base_url
            
        logger.info(f"Initialized Binance Futures Testnet client targeting: {furl}")

    def execute_futures_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None
    ) -> Dict[str, Any]:
        """
        Executes a Futures order (Market or Limit) on the Testnet.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            order_type: 'MARKET' or 'LIMIT'
            quantity: The quantity to trade
            price: The price (required for LIMIT orders)
            
        Returns:
            Dict[str, Any]: The parsed JSON response from the Binance API
            
        Raises:
            APIRequestError: If order placement fails due to API, order, or network errors.
        """
        # Log request start
        request_desc = f"{order_type} {side} {symbol} qty={quantity}"
        if price is not None:
            request_desc += f" at price {price}"
            
        logger.info(f"Sending {request_desc}")

        try:
            # Prepare API arguments
            kwargs: Dict[str, Any] = {
                "symbol": symbol,
                "side": side,
                "type": order_type,
                "quantity": quantity
            }

            if order_type == "LIMIT":
                kwargs["price"] = str(price)
                kwargs["timeInForce"] = "GTC"  # Good 'til Cancelled is standard for limit orders

            # Execute order
            response = self._client.futures_create_order(**kwargs)
            
            # Log response summary
            order_id = response.get("orderId")
            logger.info(f"Response received orderId={order_id}")
            return response

        except BinanceAPIException as e:
            msg = f"Binance API Error (status {e.status_code}, code {e.code}): {e.message}"
            logger.error(msg)
            raise APIRequestError(msg) from e
            
        except BinanceOrderException as e:
            msg = f"Binance Order Error: {e.message}"
            logger.error(msg)
            raise APIRequestError(msg) from e
            
        except RequestException as e:
            msg = f"Network Connection Error: {str(e)}"
            logger.error(msg)
            raise APIRequestError(msg) from e
            
        except Exception as e:
            msg = f"Unexpected Error during order execution: {str(e)}"
            logger.error(msg)
            raise APIRequestError(msg) from e
