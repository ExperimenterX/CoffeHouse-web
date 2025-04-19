from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class OrderBase(BaseModel):
    total_amt: Optional[float]
    payment_method: Optional[str]
    prepared_by: Optional[str]

class OrderCreate(OrderBase):
    pass

class OrderRead(OrderBase):
    order_id: int
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)