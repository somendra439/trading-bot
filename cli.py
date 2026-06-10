#!/usr/bin/env python3
"""
Trading Bot CLI — Binance Futures Testnet
Usage examples are in README.md
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceFuturesClient
from bot.logging_config import setup_logger
from bot.orders import place_order

load_dotenv()
logger = setup_logger()


def get_credentials() -> tuple[str, str]:
    """Load API credentials from environment variables."""
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print("\n[ERROR] API credentials not found.")
        print("Create a .env file with:")
        print("  BINANCE_API_KEY=your_key_here")
        print("  BINANCE_API_SECRET=your_secret_here\n")
        sys.exit(1)

    return api_key, api_secret


def print_order_summary(symbol: str, side: str, order_type: str, quantity: str,
                         price: str = None, stop_price: str = None) -> None:
    """Print a clean summary of the order being placed."""
    print("\n" + "=" * 50)
    print("  ORDER REQUEST")
    print("=" * 50)
    print(f"  Symbol     : {symbol.upper()}")
    print(f"  Side       : {side.upper()}")
    print(f"  Type       : {order_type.upper()}")
    print(f"  Quantity   : {quantity}")
    if price:
        print(f"  Price      : {price}")
    if stop_price:
        print(f"  Stop Price : {stop_price}")
    print("=" * 50)


def print_order_result(result: dict) -> None:
    """Print order response in a clean format."""
    if not result["success"]:
        print(f"\n  FAILED: {result['error']}\n")
        return

    order = result["order"]
    print("\n" + "=" * 50)
    print("  ORDER RESPONSE")
    print("=" * 50)
    print(f"  Order ID     : {order.get('orderId', 'N/A')}")
    print(f"  Status       : {order.get('status', 'N/A')}")
    print(f"  Symbol       : {order.get('symbol', 'N/A')}")
    print(f"  Side         : {order.get('side', 'N/A')}")
    print(f"  Type         : {order.get('type', 'N/A')}")
    print(f"  Orig Qty     : {order.get('origQty', 'N/A')}")
    print(f"  Executed Qty : {order.get('executedQty', 'N/A')}")
    avg_price = order.get('avgPrice', '0')
    print(f"  Avg Price    : {avg_price if avg_price and avg_price != '0' else 'N/A (market pending)'}")
    print("=" * 50)
    print("  SUCCESS: Order placed on Binance Futures Testnet!\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Limit SELL:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000

  Stop-Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 95000
        """,
    )

    parser.add_argument("--symbol",     required=True,  help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side",       required=True,  help="BUY or SELL")
    parser.add_argument("--type",       required=True,  dest="order_type", help="MARKET, LIMIT, or STOP_MARKET")
    parser.add_argument("--quantity",   required=True,  help="Order quantity")
    parser.add_argument("--price",      required=False, default=None, help="Limit price (required for LIMIT orders)")
    parser.add_argument("--stop-price", required=False, default=None, dest="stop_price",
                        help="Stop price (required for STOP_MARKET orders)")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    logger.info("Trading bot started")

    # Load credentials
    api_key, api_secret = get_credentials()

    # Print what we're about to do
    print_order_summary(
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
        stop_price=args.stop_price,
    )

    # Build client
    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)

    # Place order
    result = place_order(
        client=client,
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
        stop_price=args.stop_price,
    )

    # Print result
    print_order_result(result)

    # Exit code: 0 = success, 1 = failure
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
