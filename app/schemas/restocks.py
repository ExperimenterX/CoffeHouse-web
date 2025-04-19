from pydantic import BaseModel, ConfigDict

class RestockBase(BaseModel):
    refill_quant: int

class RestockCreate(RestockBase):
    inventory_name: str
    refill_id: int

class RestockRead(RestockBase):
    inventory_name: str
    refill_id: int
    model_config = ConfigDict(from_attributes=True)