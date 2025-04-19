from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import time

class BaristaBase(BaseModel):
    start_time: Optional[time]
    end_time: Optional[time]

class BaristaCreate(BaristaBase):
    ssn: str

class BaristaRead(BaristaBase):
    ssn: str
    model_config = ConfigDict(from_attributes=True)