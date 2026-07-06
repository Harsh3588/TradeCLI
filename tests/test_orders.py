"""
Unit and integration tests for configurations, orders and client wrapping using mocking.
"""

from unittest.mock import MagicMock, patch
import pytest
from binance.exceptions import BinanceAPIException, BinanceOrderException
from requests.exceptions import ConnectionError

from bot.exceptions import ConfigurationError, APIRequestError
from bot.config import load_config
from bot.client import BinanceFuturesClient
from bot.orders import place_market_order, place_limit_order


# =====================================================================
# Configuration Tests
# =====================================================================

def test_load_config_success():
    """Tests load_config with complete environment variables."""
    with patch.dict("os.environ", {
        "API_KEY": "mock_api_key",
        "API_SECRET": "mock_api_secret",
        "BINANCE_BASE_URL": "https://testnet.binancefuture.com"
    }):
        api_key, api_secret, base_url = load_config()
        assert api_key == "mock_api_key"
        assert api_secret == "mock_api_secret"
        assert base_url == "https://testnet.binancefuture.com"


def test_load_config_missing_credentials():
    """Tests load_config raises ConfigurationError if credentials are missing."""
    with patch.dict("os.environ", {}, clear=True):
        with pytest.raises(ConfigurationError):
            load_config()


# =====================================================================
# Client and Order Mocking Tests
# =====================================================================

@patch("bot.client.Client")
def test_place_market_order_success(mock_binance_client_class):
    """Tests successful MARKET BUY order placement using mocks."""
    # Setup mock client instance
    mock_client_instance = MagicMock()
    mock_binance_client_class.return_value = mock_client_instance

    # Mock response from Binance Futures API
    mock_response = {
        "orderId": 8827103,
        "symbol": "BTCUSDT",
        "status": "FILLED",
        "clientOrderId": "custom_id_123",
        "price": "0.0",
        "avgPrice": "65123.45",
        "origQty": "0.01",
        "executedQty": "0.01",
        "side": "BUY",
        "type": "MARKET"
    }
    mock_client_instance.futures_create_order.return_value = mock_response

    # Initialize our client wrapper
    client = BinanceFuturesClient("mock_key", "mock_secret", "https://testnet.binancefuture.com")

    # Run placing market order
    result = place_market_order(client, "BTCUSDT", "BUY", 0.01)

    # Verify Binance Client method call
    mock_client_instance.futures_create_order.assert_called_once_with(
        symbol="BTCUSDT",
        side="BUY",
        type="MARKET",
        quantity=0.01
    )

    # Verify structured output results
    assert result["request"]["symbol"] == "BTCUSDT"
    assert result["request"]["side"] == "BUY"
    assert result["request"]["type"] == "MARKET"
    assert result["request"]["quantity"] == 0.01
    assert result["request"]["price"] is None

    assert result["response"]["order_id"] == 8827103
    assert result["response"]["status"] == "FILLED"
    assert result["response"]["executed_qty"] == 0.01
    assert result["response"]["avg_price"] == 65123.45


@patch("bot.client.Client")
def test_place_limit_order_success(mock_binance_client_class):
    """Tests successful LIMIT SELL order placement using mocks."""
    mock_client_instance = MagicMock()
    mock_binance_client_class.return_value = mock_client_instance

    # Limit response: usually status is 'NEW' and executedQty is '0.0'
    mock_response = {
        "orderId": 8827105,
        "symbol": "BTCUSDT",
        "status": "NEW",
        "clientOrderId": "custom_id_125",
        "price": "67500.0",
        "avgPrice": "0.0",
        "origQty": "0.05",
        "executedQty": "0.0",
        "side": "SELL",
        "type": "LIMIT"
    }
    mock_client_instance.futures_create_order.return_value = mock_response

    client = BinanceFuturesClient("mock_key", "mock_secret", "https://testnet.binancefuture.com")
    result = place_limit_order(client, "BTCUSDT", "SELL", 0.05, 67500.0)

    mock_client_instance.futures_create_order.assert_called_once_with(
        symbol="BTCUSDT",
        side="SELL",
        type="LIMIT",
        quantity=0.05,
        price="67500.0",
        timeInForce="GTC"
    )

    assert result["request"]["price"] == 67500.0
    assert result["response"]["order_id"] == 8827105
    assert result["response"]["status"] == "NEW"
    assert result["response"]["executed_qty"] == 0.0
    # Average price falls back to the response 'price' (67500.0) if avgPrice is 0.0
    assert result["response"]["avg_price"] == 67500.0


@patch("bot.client.Client")
def test_order_binance_api_exception(mock_binance_client_class):
    """Tests that BinanceAPIException is wrapped properly in APIRequestError."""
    mock_client_instance = MagicMock()
    mock_binance_client_class.return_value = mock_client_instance

    # Create dummy response structure to feed BinanceAPIException
    dummy_response = MagicMock()
    dummy_response.status_code = 400
    dummy_response.headers = {}
    dummy_response.text = '{"code": -2015, "msg": "Invalid API-key, IP, or permissions for action."}'
    
    binance_api_exception = BinanceAPIException(dummy_response, 400, dummy_response.text)
    mock_client_instance.futures_create_order.side_effect = binance_api_exception

    client = BinanceFuturesClient("mock_key", "mock_secret", "https://testnet.binancefuture.com")

    with pytest.raises(APIRequestError, match="Binance API Error"):
        place_market_order(client, "BTCUSDT", "BUY", 0.01)


@patch("bot.client.Client")
def test_order_network_exception(mock_binance_client_class):
    """Tests that ConnectionError is wrapped properly in APIRequestError."""
    mock_client_instance = MagicMock()
    mock_binance_client_class.return_value = mock_client_instance
    
    mock_client_instance.futures_create_order.side_effect = ConnectionError("Connection refused by peer")

    client = BinanceFuturesClient("mock_key", "mock_secret", "https://testnet.binancefuture.com")

    with pytest.raises(APIRequestError, match="Network Connection Error"):
        place_market_order(client, "BTCUSDT", "BUY", 0.01)
