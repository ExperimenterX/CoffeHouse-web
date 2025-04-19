from pydantic import BaseModel, ConfigDict
from datetime import time

class PromoWindowBase(BaseModel):
    start_time: time
    end_time: time
    day: str

class PromoWindowCreate(PromoWindowBase):
    promo_id: int

class PromoWindowRead(PromoWindowBase):
    promo_id: int
    model_config = ConfigDict(from_attributes=True)