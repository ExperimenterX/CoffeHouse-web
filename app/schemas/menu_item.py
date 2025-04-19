from pydantic import BaseModel, ConfigDict
from typing import Optional

class MenuItemBase(BaseModel):
    type: Optional[str]
    size: Optional[str]
    price: Optional[float]
    hot_or_cold: Optional[str]

class MenuItemCreate(MenuItemBase):
    name: str

class MenuItemRead(MenuItemBase):
    name: str
    model_config = ConfigDict(from_attributes=True)