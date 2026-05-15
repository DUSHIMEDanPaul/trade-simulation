from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum

class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class OrderType(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"

class MarketOrder(BaseModel):
    order_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: float
    price: Optional[float] = None
    timestamp: datetime = datetime.utcnow()

class TradeEvent(BaseModel):
    trade_id: str
    order_id: str
    symbol: str
    price: float
    quantity: float
    side: OrderSide
    timestamp: datetime = datetime.utcnow()
