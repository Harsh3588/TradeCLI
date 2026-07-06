"""
Configuration module for loading and validating environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from bot.exceptions import ConfigurationError

# Find the project root and load the .env file from there
root_dir = Path(__file__).resolve().parent.parent
env_path = root_dir / ".env"

if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()


def load_config() -> tuple[str, str, str]:
    """
    Loads and validates environment variables.
    
    Returns:
        tuple[str, str, str]: API_KEY, API_SECRET, BASE_URL
        
    Raises:
        ConfigurationError: If any required setting is missing.
    """
    api_key = os.getenv("API_KEY") or os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("API_SECRET") or os.getenv("BINANCE_API_SECRET")
    base_url = os.getenv("BINANCE_BASE_URL") or os.getenv("BASE_URL")
    
    if not api_key:
        raise ConfigurationError("API Key (API_KEY) is missing.")
    if not api_secret:
        raise ConfigurationError("API Secret (API_SECRET) is missing.")
    if not base_url:
        raise ConfigurationError("Base URL (BINANCE_BASE_URL) is missing.")
        
    return api_key, api_secret, base_url
