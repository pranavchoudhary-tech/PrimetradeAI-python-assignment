import hmac
import hashlib
import time
import urllib.parse
import logging
import requests
from typing import Dict, Any, Optional

logger = logging.getLogger("trading_bot")

class BinanceError(Exception):
    pass

class BinanceAPIError(BinanceError):
    def __init__(self, status_code: int, code: int, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error (HTTP {status_code}) [{code}]: {message}")

class BinanceNetworkError(BinanceError):
    pass

class BinanceFuturesClient:
    def __init__(self, api_key: str, api_secret: str, base_url: str = "https://testnet.binancefuture.com", dry_run: bool = False):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.dry_run = dry_run
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })
        
        self.time_offset_ms = 0
        if not self.dry_run:
            self.sync_server_time()

    def sync_server_time(self) -> int:
        url = f"{self.base_url}/fapi/v1/time"
        logger.debug(f"Syncing server time using endpoint: {url}")
        try:
            start_time = time.time()
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                server_time = response.json()["serverTime"]
                latency = int((time.time() - start_time) * 1000 / 2)
                local_time_ms = int(time.time() * 1000)
                self.time_offset_ms = (server_time + latency) - local_time_ms
                logger.debug(
                    f"Time sync success. Server time: {server_time}ms, "
                    f"Estimated Latency: {latency}ms, Offset: {self.time_offset_ms}ms"
                )
                return self.time_offset_ms
            else:
                logger.warning("Could not sync server time. Defaulting to local clock.")
        except Exception as e:
            logger.warning(f"Failed to reach time sync endpoint: {e}. Defaulting to local clock.")
        return 0

    def get_timestamp(self) -> int:
        return int(time.time() * 1000) + self.time_offset_ms

    def _sign_payload(self, query_string: str) -> str:
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def request(self, method: str, path: str, params: Optional[Dict[str, Any]] = None, signed: bool = True) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        req_params = params.copy() if params else {}

        if signed:
            req_params["timestamp"] = self.get_timestamp()
            req_params["recvWindow"] = 5000
            
            query_str = urllib.parse.urlencode(sorted(req_params.items()))
            signature = self._sign_payload(query_str)
            query_str += f"&signature={signature}"
        else:
            query_str = urllib.parse.urlencode(sorted(req_params.items())) if req_params else ""

        logger.debug(f"Outbound API Request: {method} {url} | Params: {query_str}")

        if self.dry_run:
            import random
            time.sleep(0.3)  
            
            symbol = req_params.get("symbol", "BTCUSDT")
            side = req_params.get("side", "BUY")
            order_type = req_params.get("type", "MARKET")
            qty = req_params.get("quantity", "1.0")
            
            sim_order_id = random.randint(1000000000, 9999999999)
            
            if order_type == "MARKET":
                avg_price = str(random.uniform(62000, 63000) if "BTC" in symbol else random.uniform(3000, 3500))
                avg_price = f"{float(avg_price):.2f}"
                sim_response = {
                    "orderId": sim_order_id,
                    "symbol": symbol,
                    "status": "FILLED",
                    "clientOrderId": "dry_run_" + str(int(time.time())),
                    "price": "0.00",
                    "avgPrice": avg_price,
                    "origQty": qty,
                    "executedQty": qty,
                    "cumQty": qty,
                    "cumQuote": f"{float(qty) * float(avg_price):.5f}",
                    "timeInForce": "GTC",
                    "type": "MARKET",
                    "reduceOnly": False,
                    "closePosition": False,
                    "side": side,
                    "positionSide": "BOTH",
                    "stopPrice": "0.00",
                    "workingType": "CONTRACT_PRICE",
                    "priceProtect": False,
                    "origType": "MARKET",
                    "updateTime": int(time.time() * 1000)
                }
            elif order_type == "LIMIT":
                price = req_params.get("price", "60000.00")
                sim_response = {
                    "orderId": sim_order_id,
                    "symbol": symbol,
                    "status": "NEW",
                    "clientOrderId": "dry_run_" + str(int(time.time())),
                    "price": f"{float(price):.2f}",
                    "avgPrice": "0.00",
                    "origQty": qty,
                    "executedQty": "0.00",
                    "cumQty": "0.00",
                    "cumQuote": "0.00000",
                    "timeInForce": "GTC",
                    "type": "LIMIT",
                    "reduceOnly": False,
                    "closePosition": False,
                    "side": side,
                    "positionSide": "BOTH",
                    "stopPrice": "0.00",
                    "workingType": "CONTRACT_PRICE",
                    "priceProtect": False,
                    "origType": "LIMIT",
                    "updateTime": int(time.time() * 1000)
                }
            else:  
                stop_price = req_params.get("stopPrice", "59000.00")
                sim_response = {
                    "orderId": sim_order_id,
                    "symbol": symbol,
                    "status": "NEW",
                    "clientOrderId": "dry_run_" + str(int(time.time())),
                    "price": "0.00",
                    "avgPrice": "0.00",
                    "origQty": qty,
                    "executedQty": "0.00",
                    "cumQty": "0.00",
                    "cumQuote": "0.00000",
                    "timeInForce": "GTC",
                    "type": "STOP_MARKET",
                    "reduceOnly": False,
                    "closePosition": False,
                    "side": side,
                    "positionSide": "BOTH",
                    "stopPrice": f"{float(stop_price):.2f}",
                    "workingType": "CONTRACT_PRICE",
                    "priceProtect": False,
                    "origType": "STOP_MARKET",
                    "updateTime": int(time.time() * 1000)
                }
            
            logger.debug(f"[DRY RUN] Simulated Outbound Request query string successfully generated.")
            logger.debug(f"[DRY RUN] Simulated Inbound Response: Status 200 | Body: {sim_response}")
            return sim_response

        try:
            if method.upper() == "POST":
                response = self.session.post(f"{url}?{query_str}", timeout=15)
            elif method.upper() == "GET":
                response = self.session.get(f"{url}?{query_str}", timeout=15)
            elif method.upper() == "DELETE":
                response = self.session.delete(f"{url}?{query_str}", timeout=15)
            else:
                response = self.session.request(method, f"{url}?{query_str}", timeout=15)

        except requests.exceptions.RequestException as e:
            logger.error(f"Network request failure: {e}", exc_info=True)
            raise BinanceNetworkError(f"Network error during API call: {e}")

        logger.debug(f"Inbound API Response: Status {response.status_code} | Body: {response.text}")

        if not response.ok:
            try:
                err_data = response.json()
                code = err_data.get("code", -1)
                msg = err_data.get("msg", "Unknown error response from server.")
            except ValueError:
                code = -1
                msg = f"Non-JSON response: {response.text}"
            
            raise BinanceAPIError(
                status_code=response.status_code,
                code=code,
                message=msg
            )

        try:
            return response.json()
        except ValueError as e:
            logger.error(f"Failed to parse server JSON response: {e}")
            raise BinanceError(f"Failed to parse server response as JSON: {response.text}")
