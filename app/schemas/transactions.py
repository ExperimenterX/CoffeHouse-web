from pydantic import BaseModel, ConfigDict
from datetime import datetime

class TransactionBase(BaseModel):
    type: str

class TransactionCreate(TransactionBase):
    pass

class TransactionRead(TransactionBase):
    trans_id: int
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)