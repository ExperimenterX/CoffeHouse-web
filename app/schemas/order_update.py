from pydantic import BaseModel, ConfigDict

class OrderUpdateBase(BaseModel):
    trans_id: int
    order_id: int

class OrderUpdateCreate(OrderUpdateBase):
    pass

class OrderUpdateRead(OrderUpdateBase):
    model_config = ConfigDict(from_attributes=True)