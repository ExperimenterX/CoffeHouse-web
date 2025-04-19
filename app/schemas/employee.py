from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional

class EmployeeBase(BaseModel):
    name: str
    email: EmailStr
    salary: Optional[float]

class EmployeeCreate(EmployeeBase):
    ssn: str

class EmployeeRead(EmployeeBase):
    ssn: str
    model_config = ConfigDict(from_attributes=True)