from pydantic import BaseModel, ConfigDict
from typing import Optional

class PromotionBase(BaseModel):
    discount: float
    day: Optional[str]
    description: Optional[str]

class PromotionCreate(PromotionBase):
    pass

class PromotionRead(PromotionBase):
    promo_id: int
    model_config = ConfigDict(from_attributes=True)