from pydantic import BaseModel, ConfigDict

class ShiftBase(BaseModel):
    barista_ssn: str
    day: str

class ShiftCreate(ShiftBase):
    pass

class ShiftRead(ShiftBase):
    model_config = ConfigDict(from_attributes=True)