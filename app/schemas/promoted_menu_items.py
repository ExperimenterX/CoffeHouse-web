from pydantic import BaseModel, ConfigDict

class PromotedMenuItemBase(BaseModel):
    promo_id: int
    name: str

class PromotedMenuItemCreate(PromotedMenuItemBase):
    pass

class PromotedMenuItemRead(PromotedMenuItemBase):
    model_config = ConfigDict(from_attributes=True)