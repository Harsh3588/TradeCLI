"""
Logging configuration for the Binance Futures Trading Bot.
"""

import logging
from pathlib import Path


def setup_logging() -> None:
    """Configures the logging system to write to logs/trading_bot.log."""
    # Find the project root directory
    bot_dir = Path(__file__).resolve().parent
    root_dir = bot_dir.parent
    logs_dir = root_dir / "logs"
    
    # Ensure logs directory exists
    logs_dir.mkdir(exist_ok=True)
    
    log_file = logs_dir / "trading_bot.log"
    
    # Log format: Timestamp Log Level Logger/Module Message
    # Match the user format: 2026-07-06 12:10:05 INFO client Sending MARKET BUY BTCUSDT
    log_format = "%(asctime)s %(levelname)s %(name)s %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # Create file handler
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(logging.Formatter(fmt=log_format, datefmt=date_format))
    
    # Configure the root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Remove existing handlers to avoid duplicates if setup_logging is called multiple times
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
        
    root_logger.addHandler(file_handler)
