from pydantic import BaseModel
from datetime import datetime
from typing import Literal
from datetime import time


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

class BaristaOut(BaseModel):
    name: str
    ssn: str
    start_time: time
    end_time: time

    class Config:
        orm_mode = True

class ManagerOut(BaseModel):
    name: str
    ssn: str
    ownership: float

    class Config:
        from_attributes = True