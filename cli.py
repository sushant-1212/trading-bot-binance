#!/usr/bin/env python3
"""
Trading Bot CLI — Binance Futures Testnet
"""

import argparse
import os
import sys

from bot.client import BinanceFuturesClient, BinanceAPIError
from bot.orders import place_order
from bot.validators import ValidationError
from bot.logging_config import setup_logger

logger = setup_logger("cli")

BANNER = """
╔══════════════════════════════════════════╗
║   Binance Futures Testnet Trading Bot    ║
║   USDT-M Perpetual Futures               ║
╚══════════════════════════════════════════╝
"""


def get_credentials() -> tuple[str, str]:
    api_key = os.environ.get("BINANCE_API_KEY", "")
    api_secret = os.environ.get("BINANCE_API_SECRET", "")
    if not api_key or not api_secret:
        print("✗ Missing credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET env vars.")
        logger.error("Missing API credentials in environment variables.")
        sys.exit(1)
    return api_key, api_secret


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3200

  # Stop-Market BUY (bonus)
  python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 65000
        """,
    )

    parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", "-t",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET", "market", "limit", "stop_market"],
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    parser.add_argument(
        "--quantity", "-q",
        required=True,
        help="Order quantity (e.g. 0.001 for BTC)",
    )
    parser.add_argument(
        "--price", "-p",
        default=None,
        help="Limit price (required for LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        default=None,
        dest="stop_price",
        help="Stop trigger price (required for STOP_MARKET orders)",
    )

    return parser


def main():
    print(BANNER)
    parser = build_parser()
    args = parser.parse_args()

    api_key, api_secret = get_credentials()
    client = BinanceFuturesClient(api_key, api_secret)

    logger.info(
        "CLI invoked | symbol=%s side=%s type=%s qty=%s price=%s stop_price=%s",
        args.symbol, args.side, args.order_type,
        args.quantity, args.price, args.stop_price,
    )

    try:
        place_order(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
        print("\n✓ Order submitted successfully.\n")
        logger.info("CLI completed successfully.")

    except ValidationError as e:
        print(f"\n✗ Validation Error: {e}\n")
        sys.exit(2)
    except BinanceAPIError as e:
        print(f"\n✗ Binance API Error [{e.code}]: {e.message}\n")
        sys.exit(3)
    except ConnectionError as e:
        print(f"\n✗ Network Error: {e}\n")
        sys.exit(4)
    except Exception as e:
        logger.exception("Unexpected error: %s", str(e))
        print(f"\n✗ Unexpected error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
