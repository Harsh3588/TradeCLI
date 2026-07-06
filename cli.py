"""
Command-line interface for the Binance Futures Testnet Trading Bot.
Supports standard arguments and an interactive console menu fallback.
"""

import argparse
import logging
import os
import sys
from typing import Any, Dict

# Ensure modern Windows consoles support ANSI escape sequences for coloring
if sys.platform == "win32":
    os.system("color")

from bot.exceptions import ConfigurationError, ValidationError, APIRequestError, TradingBotError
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

# Color configurations
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"

logger = logging.getLogger("cli")


def print_banner() -> None:
    """Prints a professional ASCI art banner."""
    print(f"{CYAN}{BOLD}==================================================")
    print("      BINANCE FUTURES TESTNET TRADING BOT       ")
    print(f"=================================================={RESET}")


def format_order_summary(request: Dict[str, Any], response: Dict[str, Any]) -> None:
    """Prints a professional order request and response summary."""
    print(f"\n{BOLD}=========================={RESET}")
    print(f"{BOLD}ORDER REQUEST{RESET}")
    print(f"{BOLD}============={RESET}")
    print(f"Symbol:    {request['symbol']}")
    print(f"Side:      {request['side']}")
    print(f"Type:      {request['type']}")
    print(f"Quantity:  {request['quantity']}")
    if request["price"] is not None:
        print(f"Price:     {request['price']}")
        
    print(f"{BOLD}=========================={RESET}")
    print(f"{BOLD}ORDER RESPONSE{RESET}")
    print(f"{BOLD}=============={RESET}")
    print(f"Order ID:          {response['order_id']}")
    print(f"Status:            {response['status']}")
    print(f"Executed Quantity: {response['executed_qty']}")
    print(f"Average Price:     {response['avg_price']}")
    print(f"Result:            {GREEN}Order placed successfully.{RESET}\n")


def print_error_box(title: str, message: str) -> None:
    """Prints a clean error notification box to the terminal."""
    print(f"\n{RED}{BOLD}==========================================")
    print(f"ERROR: {title}")
    print(f"------------------------------------------")
    print(message)
    print(f"=========================================={RESET}\n")


def run_interactive_menu() -> tuple[str, str, str, float, float | None]:
    """Runs a pretty interactive console menu to collect order parameters."""
    print_banner()
    print(f"{YELLOW}Interactive order placement mode. Follow the prompts.{RESET}\n")
    
    # 1. Select Symbol
    symbols_list = sorted(list(SUPPORTED_SYMBOLS))
    print(f"{BOLD}Select Symbol:{RESET}")
    for idx, sym in enumerate(symbols_list, 1):
        print(f"  {idx}. {sym}")
    
    while True:
        try:
            choice = input(f"Enter choice (1-{len(symbols_list)}) [Default 1: BTCUSDT]: ").strip()
            if not choice:
                symbol = "BTCUSDT"
                break
            
            idx_choice = int(choice)
            if 1 <= idx_choice <= len(symbols_list):
                symbol = symbols_list[idx_choice - 1]
                break
            print(f"{RED}Invalid choice. Please pick between 1 and {len(symbols_list)}.{RESET}")
        except ValueError:
            # Maybe they typed the symbol name directly
            candidate = choice.upper()
            if candidate in SUPPORTED_SYMBOLS:
                symbol = candidate
                break
            print(f"{RED}Invalid choice. Choose a number or type a valid symbol.{RESET}")
            
    print(f"Selected Symbol: {GREEN}{symbol}{RESET}\n")
    
    # 2. Select Side
    print(f"{BOLD}Select Side:{RESET}")
    print("  1. BUY")
    print("  2. SELL")
    while True:
        choice = input("Enter choice (1-2) [Default 1: BUY]: ").strip()
        if not choice or choice == "1":
            side = "BUY"
            break
        elif choice == "2":
            side = "SELL"
            break
        elif choice.upper() in {"BUY", "SELL"}:
            side = choice.upper()
            break
        print(f"{RED}Invalid choice. Select 1, 2, BUY, or SELL.{RESET}")
        
    print(f"Selected Side: {GREEN}{side}{RESET}\n")
    
    # 3. Select Order Type
    print(f"{BOLD}Select Order Type:{RESET}")
    print("  1. MARKET")
    print("  2. LIMIT")
    while True:
        choice = input("Enter choice (1-2) [Default 1: MARKET]: ").strip()
        if not choice or choice == "1":
            order_type = "MARKET"
            break
        elif choice == "2":
            order_type = "LIMIT"
            break
        elif choice.upper() in {"MARKET", "LIMIT"}:
            order_type = choice.upper()
            break
        print(f"{RED}Invalid choice. Select 1, 2, MARKET, or LIMIT.{RESET}")
        
    print(f"Selected Order Type: {GREEN}{order_type}{RESET}\n")
    
    # 4. Enter Quantity
    while True:
        qty_str = input(f"Enter Quantity (e.g. 0.001): ").strip()
        try:
            qty = float(qty_str)
            # Perform a quick pre-validation so we don't proceed with invalid data
            validate_quantity(qty)
            break
        except ValidationError as e:
            print(f"{RED}Validation Error: {e}{RESET}")
        except ValueError:
            print(f"{RED}Please enter a valid numeric value for Quantity.{RESET}")
            
    print(f"Quantity: {GREEN}{qty}{RESET}\n")
    
    # 5. Enter Price (if LIMIT)
    price = None
    if order_type == "LIMIT":
        while True:
            price_str = input(f"Enter Limit Price (e.g. 105000): ").strip()
            try:
                price = float(price_str)
                validate_price(price, "LIMIT")
                break
            except ValidationError as e:
                print(f"{RED}Validation Error: {e}{RESET}")
            except ValueError:
                print(f"{RED}Please enter a valid numeric value for Price.{RESET}")
        print(f"Price: {GREEN}{price}{RESET}\n")
        
    # 6. Confirm Order
    print(f"{CYAN}--------------------------------------------------")
    print(f"{BOLD}Confirm Order Details:{RESET}")
    print(f"  Symbol:   {symbol}")
    print(f"  Side:     {side}")
    print(f"  Type:     {order_type}")
    print(f"  Quantity: {qty}")
    if price is not None:
        print(f"  Price:    {price}")
    print(f"{CYAN}--------------------------------------------------{RESET}")
    
    confirm = input("Proceed with placing order? (y/n) [y]: ").strip().lower()
    if confirm in {"", "y", "yes"}:
        return symbol, side, order_type, qty, price
    else:
        print(f"{YELLOW}Order cancelled by user.{RESET}")
        sys.exit(0)


def main() -> None:
    # 1. Initialize logging
    setup_logging()
    logger.info("Application start")
    
    # 2. Build Parser
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot CLI",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument("--symbol", type=str, help="Trading symbol (e.g. BTCUSDT)")
    parser.add_argument("--side", type=str, help="Order side: BUY or SELL")
    parser.add_argument("--type", type=str, help="Order type: MARKET or LIMIT")
    parser.add_argument("--qty", type=float, help="Order quantity (greater than 0)")
    parser.add_argument("--price", type=float, help="Limit price (required for LIMIT orders)")
    parser.add_argument("-i", "--interactive", action="store_true", help="Launch interactive menu mode")
    
    # 3. Read environment config
    try:
        api_key, api_secret, base_url = load_config()
    except ConfigurationError as e:
        logger.error(f"Configuration Error: {e}")
        print_error_box("Missing API Credentials", str(e))
        sys.exit(1)
        
    # Check if we should fall back to interactive mode
    # Trigger interactive mode if the -i flag is set OR if no execution arguments are passed
    is_interactive = parser.parse_args().interactive or (len(sys.argv) == 1)
    
    if is_interactive:
        logger.info("Starting in Interactive mode")
        symbol, side, order_type, qty, price = run_interactive_menu()
        logger.info(f"Interactive inputs collected: symbol={symbol}, side={side}, type={order_type}, qty={qty}, price={price}")
    else:
        # Standard CLI mode
        args = parser.parse_args()
        logger.info(f"CLI arguments parsed: {vars(args)}")
        
        symbol = args.symbol
        side = args.side
        order_type = args.type
        qty = args.qty
        price = args.price
        
    # 4. Perform Validations
    try:
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        order_type = validate_order_type(order_type)
        qty = validate_quantity(qty)
        price = validate_price(price, order_type)
    except ValidationError as e:
        # Note: validators.py already logged the error
        print_error_box("Validation Error", str(e))
        sys.exit(1)
        
    # 5. Initialize client and execute order
    try:
        client = BinanceFuturesClient(api_key, api_secret, base_url)
        
        if order_type == "MARKET":
            result = place_market_order(client, symbol, side, qty)
        else:
            # We already validated that price is float for limit
            assert price is not None
            result = place_limit_order(client, symbol, side, qty, price)
            
        # 6. Output Professional Summary
        format_order_summary(result["request"], result["response"])
        
    except APIRequestError as e:
        # Note: client.py already logged this error with details
        print_error_box("API Request Failed", str(e))
        sys.exit(1)
    except Exception as e:
        msg = f"An unexpected error occurred: {str(e)}"
        logger.exception("Unexpected exception in main thread")
        print_error_box("Unexpected Error", f"{msg}\nPlease check logs/trading_bot.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()
