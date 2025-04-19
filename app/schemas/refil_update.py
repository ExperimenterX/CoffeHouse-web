from pydantic import BaseModel, ConfigDict

class RefilUpdateBase(BaseModel):
    trans_id: int
    refill_id: int

class RefilUpdateCreate(RefilUpdateBase):
    pass

class RefilUpdateRead(RefilUpdateBase):
    model_config = ConfigDict(from_attributes=True)