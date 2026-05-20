import re

class ValidationError(ValueError):
    pass

def validate_symbol(symbol: str) -> str:
    if not symbol:
        raise ValidationError("Symbol must not be empty.")
    
    clean_symbol = symbol.strip().upper()
    if not re.match(r"^[A-Z0-9]{2,12}$", clean_symbol):
        raise ValidationError(
            f"Invalid symbol format: '{symbol}'. Must be alphanumeric, e.g., 'BTCUSDT'."
        )
    return clean_symbol

def validate_side(side: str) -> str:
    if not side:
        raise ValidationError("Side must not be empty.")
    
    clean_side = side.strip().upper()
    if clean_side not in ["BUY", "SELL"]:
        raise ValidationError(f"Invalid side: '{side}'. Must be either 'BUY' or 'SELL'.")
    return clean_side

def validate_order_type(order_type: str) -> str:
    if not order_type:
        raise ValidationError("Order type must not be empty.")
    
    clean_type = order_type.strip().upper()
    valid_types = ["MARKET", "LIMIT", "STOP_MARKET"]
    if clean_type not in valid_types:
        raise ValidationError(
            f"Invalid order type: '{order_type}'. Supported types: {', '.join(valid_types)}."
        )
    return clean_type

def validate_quantity(quantity: str) -> float:
    try:
        val = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Quantity must be a valid number. Got '{quantity}'.")
    
    if val <= 0:
        raise ValidationError(f"Quantity must be greater than zero. Got {val}.")
    return val

def validate_price(price: str, order_type: str) -> float:
    if order_type.upper() == "LIMIT":
        if price is None or str(price).strip() == "":
            raise ValidationError("Price is required for LIMIT orders.")
        
        try:
            val = float(price)
        except ValueError:
            raise ValidationError(f"Price must be a valid number. Got '{price}'.")
        
        if val <= 0:
            raise ValidationError(f"Price must be greater than zero. Got {val}.")
        return val
    return None

def validate_stop_price(stop_price: str, order_type: str) -> float:
    if order_type.upper() == "STOP_MARKET":
        if stop_price is None or str(stop_price).strip() == "":
            raise ValidationError("Stop price (trigger price) is required for STOP_MARKET orders.")
        
        try:
            val = float(stop_price)
        except ValueError:
            raise ValidationError(f"Stop price must be a valid number. Got '{stop_price}'.")
        
        if val <= 0:
            raise ValidationError(f"Stop price must be greater than zero. Got {val}.")
        return val
    return None
