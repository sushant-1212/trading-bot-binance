from typing import Optional

from .client import BinanceFuturesClient, BinanceAPIError
from .logging_config import setup_logger
from .validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
    ValidationError,
)

logger = setup_logger("orders")


def format_order_response(response: dict) -> str:
    lines = [
        "",
        "─" * 50,
        "  ORDER PLACED SUCCESSFULLY",
        "─" * 50,
        f"  Order ID     : {response.get('orderId', 'N/A')}",
        f"  Symbol       : {response.get('symbol', 'N/A')}",
        f"  Side         : {response.get('side', 'N/A')}",
        f"  Type         : {response.get('type', 'N/A')}",
        f"  Status       : {response.get('status', 'N/A')}",
        f"  Quantity     : {response.get('origQty', 'N/A')}",
        f"  Executed Qty : {response.get('executedQty', 'N/A')}",
        f"  Avg Price    : {response.get('avgPrice', 'N/A')}",
        f"  Price        : {response.get('price', 'N/A')}",
        f"  Time In Force: {response.get('timeInForce', 'N/A')}",
        "─" * 50,
    ]
    return "\n".join(lines)


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> dict:
    # Validate inputs
    try:
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        order_type = validate_order_type(order_type)
        qty = validate_quantity(quantity)
        p = validate_price(price, order_type)
        sp = validate_stop_price(stop_price, order_type)
    except ValidationError as e:
        logger.error("Validation failed: %s", str(e))
        raise

    # Print request summary
    print("\n── Order Request Summary ──────────────────────")
    print(f"  Symbol    : {symbol}")
    print(f"  Side      : {side}")
    print(f"  Type      : {order_type}")
    print(f"  Quantity  : {qty}")
    if p:
        print(f"  Price     : {p}")
    if sp:
        print(f"  Stop Price: {sp}")
    print("────────────────────────────────────────────────")

    # Place order
    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=qty,
            price=p,
            stop_price=sp,
        )
        logger.info("Order placed successfully | orderId=%s status=%s",
                    response.get("orderId"), response.get("status"))
        print(format_order_response(response))
        return response

    except BinanceAPIError as e:
        logger.error("API error while placing order: code=%s msg=%s", e.code, e.message)
        print(f"\n✗ API Error {e.code}: {e.message}")
        raise
    except ConnectionError as e:
        logger.error("Connection error while placing order: %s", str(e))
        print(f"\n✗ Connection Error: {e}")
        raise
