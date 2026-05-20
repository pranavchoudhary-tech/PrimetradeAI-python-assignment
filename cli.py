import argparse
import sys
import os
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot.logging_config import setup_logging
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
    ValidationError
)
from bot.client import BinanceFuturesClient, BinanceAPIError, BinanceNetworkError, BinanceError
from bot.orders import OrderManager

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
from rich.theme import Theme

custom_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "error": "bold red",
    "success": "bold green",
    "highlight": "bold magenta"
})
console = Console(theme=custom_theme)

def load_credentials(env_path: Optional[str] = None) -> tuple[Optional[str], Optional[str]]:
    if env_path and os.path.exists(env_path):
        load_dotenv(dotenv_path=env_path)
    else:
        load_dotenv()

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    return api_key, api_secret

banner_printed = False

def print_welcome_banner():
    global banner_printed
    if banner_printed:
        return
    banner = """
 █ █ █▀▀ █▀▄ █ █▄ █ ▄▀  █▀▀   █▀▀ █ █ ▀█▀ █ █ █▀▄ █▀▀ █▀▀
 █▄█ █▀▀ █▄▀ █ █ ▀█ █▄█ █▀▀   █▀▀ █▄█  █  █▄█ █▀▄ █▀▀ ▀▀█
 ▀ ▀ ▀▀▀ ▀ ▀ ▀ ▀  ▀  ▀  ▀▀▀   ▀   ▀ ▀  ▀  ▀ ▀ ▀ ▀ ▀▀▀ ▀▀▀
    == Binance Futures Testnet Trading Bot (USDT-M) ==
    Runs an enhanced interactive command-line wizard (Bonus feature).
    Prompts the user step-by-step with select boxes and validation messages.
Helper to validate interactive inputs as positive numbers.
Renders a beautiful rich summary panel when an order places successfully.
Examples:
  python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.001
  
  python cli.py -s BTCUSDT -d SELL -t LIMIT -q 0.001 -p 62500
  
  python cli.py -s BTCUSDT -d SELL -t STOP_MARKET -q 0.001 -sp 59000

  python cli.py
