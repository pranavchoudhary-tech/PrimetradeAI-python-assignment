import logging
from typing import Dict, Any, Optional
from bot.client import BinanceFuturesClient

logger = logging.getLogger("trading_bot")

class OrderManager:
    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict[str, Any]:
        order_type_upper = order_type.upper()
        
        if order_type_upper == "MARKET":
            return self.place_market_order(symbol, side, quantity)
        elif order_type_upper == "LIMIT":
            if price is None:
                raise ValueError("Price must be provided for LIMIT orders.")
            return self.place_limit_order(symbol, side, quantity, price)
        elif order_type_upper == "STOP_MARKET":
            if stop_price is None:
                raise ValueError("Stop price must be provided for STOP_MARKET orders.")
            return self.place_stop_market_order(symbol, side, quantity, stop_price)
        else:
            raise ValueError(f"Unsupported order type: {order_type}")

    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict[str, Any]:
        payload = {
            "symbol": symbol,
            "side": side.upper(),
            "type": "MARKET",
            "quantity": str(quantity)
        }
        logger.info(f"Preparing MARKET {side.upper()} order for {quantity} {symbol}")
        return self.client.request("POST", "/fapi/v1/order", payload)

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> Dict[str, Any]:
        payload = {
            "symbol": symbol,
            "side": side.upper(),
            "type": "LIMIT",
            "quantity": str(quantity),
            "price": str(price),
            "timeInForce": "GTC"  
        }
        logger.info(f"Preparing LIMIT {side.upper()} order for {quantity} {symbol} at price {price}")
        return self.client.request("POST", "/fapi/v1/order", payload)

    def place_stop_market_order(self, symbol: str, side: str, quantity: float, stop_price: float) -> Dict[str, Any]:
        payload = {
            "symbol": symbol,
            "side": side.upper(),
            "type": "STOP_MARKET",
            "quantity": str(quantity),
            "stopPrice": str(stop_price),
        }
        logger.info(f"Preparing STOP_MARKET {side.upper()} trigger order for {quantity} {symbol} at stopPrice {stop_price}")
        return self.client.request("POST", "/fapi/v1/order", payload)
