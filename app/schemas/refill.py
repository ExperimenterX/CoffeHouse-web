from pydantic import BaseModel, ConfigDict
from datetime import datetime

class RefillBase(BaseModel):
    total_amt: float
    placed_by: str

class RefillCreate(RefillBase):
    pass

class RefillRead(RefillBase):
    refill_id: int
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)