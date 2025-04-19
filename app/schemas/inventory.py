from pydantic import BaseModel, ConfigDict
from typing import Optional

class InventoryBase(BaseModel):
    unit: Optional[str]
    price: float
    stock_quantity: int

class InventoryCreate(InventoryBase):
    name: str

class InventoryRead(InventoryBase):
    name: str
    model_config = ConfigDict(from_attributes=True)