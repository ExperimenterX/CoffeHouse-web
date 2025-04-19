from pydantic import BaseModel, ConfigDict

class CustomerOrderBase(BaseModel):
    item_quant: int

class CustomerOrderCreate(CustomerOrderBase):
    order_id: int
    menu_item: str

class CustomerOrderRead(CustomerOrderBase):
    order_id: int
    menu_item: str
    model_config = ConfigDict(from_attributes=True)