from typing import Optional

from .client import BinanceFuturesClient, BinanceClientError, NetworkError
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

logger = setup_logger()


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> dict:
    """
    Validate inputs and place a futures order via the Binance client.

    Returns a result dict:
        {
            "success": bool,
            "order": dict | None,
            "error": str | None,
        }
    """
    # ── Validation ──────────────────────────────────────────────────────
    try:
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        order_type = validate_order_type(order_type)
        qty = validate_quantity(quantity)
        prc = validate_price(price, order_type)
        stop_prc = validate_stop_price(stop_price, order_type)
    except ValidationError as exc:
        logger.warning(f"Validation failed: {exc}")
        return {"success": False, "order": None, "error": str(exc)}

    # ── Summary log ─────────────────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("ORDER REQUEST SUMMARY")
    logger.info(f"  Symbol     : {symbol}")
    logger.info(f"  Side       : {side}")
    logger.info(f"  Type       : {order_type}")
    logger.info(f"  Quantity   : {qty}")
    if prc:
        logger.info(f"  Price      : {prc}")
    if stop_prc:
        logger.info(f"  Stop Price : {stop_prc}")
    logger.info("=" * 60)

    # ── API call ─────────────────────────────────────────────────────────
    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=qty,
            price=prc,
            stop_price=stop_prc,
        )
        logger.info("Order placed successfully!")
        logger.info(f"  Order ID     : {response.get('orderId')}")
        logger.info(f"  Status       : {response.get('status')}")
        logger.info(f"  Executed Qty : {response.get('executedQty')}")
        logger.info(f"  Avg Price    : {response.get('avgPrice', 'N/A')}")
        logger.info("=" * 60)
        return {"success": True, "order": response, "error": None}

    except ValidationError as exc:
        logger.warning(f"Validation error: {exc}")
        return {"success": False, "order": None, "error": str(exc)}

    except BinanceClientError as exc:
        logger.error(f"Binance API error: {exc}")
        return {"success": False, "order": None, "error": str(exc)}

    except NetworkError as exc:
        logger.error(f"Network error: {exc}")
        return {"success": False, "order": None, "error": str(exc)}

    except Exception as exc:
        logger.exception(f"Unexpected error: {exc}")
        return {"success": False, "order": None, "error": f"Unexpected error: {exc}"}
