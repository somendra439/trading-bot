import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

TESTNET_BASE_URL = "https://testnet.binancefuture.com"

logger = setup_logger()


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error response."""
    pass


class NetworkError(Exception):
    """Raised on network-level failures."""
    pass


class BinanceFuturesClient:
    """Thin wrapper around Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str, base_url: str = TESTNET_BASE_URL):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _sign(self, params: Dict[str, Any]) -> str:
        """Create HMAC-SHA256 signature for request parameters."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _get(self, endpoint: str, params: Optional[Dict] = None, signed: bool = False) -> Dict:
        params = params or {}
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._sign(params)

        url = f"{self.base_url}{endpoint}"
        logger.debug(f"GET {url} | params={params}")
        try:
            response = self.session.get(url, params=params, timeout=10)
        except requests.exceptions.RequestException as exc:
            logger.error(f"Network error during GET {url}: {exc}")
            raise NetworkError(f"Network error: {exc}") from exc

        return self._handle_response(response)

    def _post(self, endpoint: str, params: Dict[str, Any], signed: bool = True) -> Dict:
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._sign(params)

        url = f"{self.base_url}{endpoint}"
        logger.debug(f"POST {url} | params={params}")
        try:
            response = self.session.post(url, data=params, timeout=10)
        except requests.exceptions.RequestException as exc:
            logger.error(f"Network error during POST {url}: {exc}")
            raise NetworkError(f"Network error: {exc}") from exc

        return self._handle_response(response)

    def _handle_response(self, response: requests.Response) -> Dict:
        logger.debug(f"Response [{response.status_code}]: {response.text[:500]}")
        try:
            data = response.json()
        except ValueError:
            raise BinanceClientError(f"Non-JSON response: {response.text}")

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            raise BinanceClientError(
                f"Binance API error {data.get('code')}: {data.get('msg', 'Unknown error')}"
            )

        return data

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def get_account_info(self) -> Dict:
        """Fetch futures account information."""
        return self._get("/fapi/v2/account", signed=True)

    def get_exchange_info(self) -> Dict:
        """Fetch exchange trading rules and symbol info."""
        return self._get("/fapi/v1/exchangeInfo")

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> Dict:
        """
        Place a futures order.

        Args:
            symbol: Trading pair, e.g. BTCUSDT
            side: BUY or SELL
            order_type: MARKET, LIMIT, or STOP_MARKET
            quantity: Order quantity
            price: Required for LIMIT orders
            stop_price: Required for STOP_MARKET orders
            time_in_force: GTC (default) | IOC | FOK — used for LIMIT orders

        Returns:
            Binance API response dict
        """
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            if price is None:
                raise ValueError("Price is required for LIMIT orders.")
            params["price"] = price
            params["timeInForce"] = time_in_force

        elif order_type == "STOP_MARKET":
            if stop_price is None:
                raise ValueError("Stop price is required for STOP_MARKET orders.")
            params["stopPrice"] = stop_price

        logger.info(
            f"Placing order | symbol={symbol} side={side} type={order_type} "
            f"qty={quantity} price={price} stopPrice={stop_price}"
        )
        return self._post("/fapi/v1/order", params=params)
