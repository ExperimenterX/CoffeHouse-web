from pydantic import BaseModel
from datetime import datetime
from typing import Literal


class MenuItemSchema(BaseModel):
    name: str
    type: str
    size: str
    price: float
    hot_or_cold: str

    class Config:
        orm_mode = True


class OrderSchema(BaseModel):
    timestamp: datetime
    total_amt: float
    payment_method: Literal["Cash", "Card"]
    prepared_by: str

    class Config:
        orm_mode = True
