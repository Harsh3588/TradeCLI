"""
Unit tests for the FastAPI web server routes.
"""

from unittest.mock import MagicMock, patch
import pytest
from fastapi.testclient import TestClient

from web.server import app
from bot.exceptions import ConfigurationError, APIRequestError

client = TestClient(app)


def test_get_symbols():
    """Tests the GET /api/symbols endpoint."""
    response = client.get("/api/symbols")
    assert response.status_code == 200
    data = response.json()
    assert "symbols" in data
    assert "BTCUSDT" in data["symbols"]
    assert "ETHUSDT" in data["symbols"]


def test_get_config_success():
    """Tests GET /api/config when valid credentials exist in .env."""
    with patch("web.server.load_config") as mock_load:
        mock_load.return_value = ("my_secret_api_key_value", "my_secret", "https://testnet.binancefuture.com")
        
        response = client.get("/api/config")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ready"
        assert "Binance Futures Testnet" in data["target"]
        assert "my_sec" in data["api_key"]  # Mask check
        assert "alue" in data["api_key"]


def test_get_config_error():
    """Tests GET /api/config when credentials are missing."""
    with patch("web.server.load_config") as mock_load:
        mock_load.side_effect = ConfigurationError("API Secret is missing.")
        
        response = client.get("/api/config")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "error"
        assert "API Secret is missing." in data["message"]


@patch("web.server.load_config")
@patch("web.server.BinanceFuturesClient")
def test_place_order_market_success(mock_client_class, mock_load):
    """Tests successful market order placement routing."""
    mock_load.return_value = ("api_key", "secret", "https://testnet.binancefuture.com")
    
    mock_client_instance = MagicMock()
    mock_client_class.return_value = mock_client_instance
    
    # Mock orders business logic call
    with patch("web.server.place_market_order") as mock_place:
        mock_place.return_value = {
            "request": {"symbol": "BTCUSDT", "side": "BUY", "type": "MARKET", "quantity": 0.005, "price": None},
            "response": {"order_id": 998822, "status": "FILLED", "executed_qty": 0.005, "avg_price": 62500.0}
        }
        
        payload = {
            "symbol": "BTCUSDT",
            "side": "BUY",
            "order_type": "MARKET",
            "quantity": 0.005
        }
        
        response = client.post("/api/order", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["request"]["symbol"] == "BTCUSDT"
        assert data["response"]["order_id"] == 998822
        assert data["response"]["status"] == "FILLED"
        assert data["response"]["avg_price"] == 62500.0


def test_place_order_validation_error():
    """Tests order placement returns 400 if validation checks fail."""
    # Price is required for Limit order but set to None
    payload = {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "order_type": "LIMIT",
        "quantity": 0.01,
        "price": None
    }
    
    response = client.post("/api/order", json=payload)
    assert response.status_code == 400
    data = response.json()
    assert "Price is required for LIMIT orders" in data["detail"]


@patch("web.server.load_config")
@patch("web.server.BinanceFuturesClient")
def test_place_order_api_error(mock_client_class, mock_load):
    """Tests that APIRequestError returns status code 502 (Bad Gateway)."""
    mock_load.return_value = ("api_key", "secret", "https://testnet.binancefuture.com")
    
    mock_client_instance = MagicMock()
    mock_client_class.return_value = mock_client_instance
    
    # Simulate API Request Failure
    mock_client_instance.execute_futures_order.side_effect = APIRequestError("Binance API Error (status 400): Filter failure.")
    
    payload = {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "order_type": "MARKET",
        "quantity": 0.01
    }
    
    response = client.post("/api/order", json=payload)
    assert response.status_code == 502
    data = response.json()
    assert "Binance API Error" in data["detail"]


def test_get_logs_endpoint():
    """Tests GET /api/logs returns logs successfully."""
    response = client.get("/api/logs?lines=5")
    assert response.status_code == 200
    data = response.json()
    assert "logs" in data
    assert isinstance(data["logs"], list)
