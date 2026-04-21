import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logger("binance_client")


class BinanceAPIError(Exception):
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error {code}: {message}")


class BinanceFuturesClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.info("BinanceFuturesClient initialized (testnet)")

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        params["timestamp"] = int(time.time() * 1000)
        query = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{BASE_URL}{endpoint}"
        signed_params = self._sign(params)
        logger.debug("REQUEST %s %s | params: %s", method.upper(), url, {
            k: v for k, v in signed_params.items() if k not in ("signature", "timestamp")
        })

        try:
            if method == "GET":
                resp = self.session.get(url, params=signed_params, timeout=10)
            else:
                resp = self.session.post(url, data=signed_params, timeout=10)

            logger.debug("RESPONSE %s | body: %s", resp.status_code, resp.text[:500])

            data = resp.json()

            if isinstance(data, dict) and "code" in data and data["code"] != 200:
                raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

            return data

        except requests.exceptions.Timeout:
            logger.error("Request timed out: %s %s", method.upper(), url)
            raise ConnectionError("Request timed out. Check your network connection.")
        except requests.exceptions.ConnectionError as e:
            logger.error("Network error: %s", str(e))
            raise ConnectionError(f"Network error: {e}")
        except requests.exceptions.JSONDecodeError:
            logger.error("Failed to parse JSON response from %s", url)
            raise ValueError("Received non-JSON response from Binance API.")

    def get_account_info(self) -> Dict[str, Any]:
        return self._request("GET", "/fapi/v2/account", {})

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        elif order_type == "STOP_MARKET":
            params["stopPrice"] = stop_price

        logger.info(
            "Placing %s %s order | symbol=%s qty=%s price=%s stopPrice=%s",
            side, order_type, symbol, quantity, price, stop_price
        )
        return self._request("POST", "/fapi/v1/order", params)
