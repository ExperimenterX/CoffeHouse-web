from pydantic import BaseModel, ConfigDict

class ManagerBase(BaseModel):
    ownership: float

class ManagerCreate(ManagerBase):
    ssn: str

class ManagerRead(ManagerBase):
    ssn: str
    model_config = ConfigDict(from_attributes=True)