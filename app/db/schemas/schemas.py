"""Request bodies and the response shapes that need filtering."""
from datetime import time
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

SSN_PATTERN = r"^\d{3}-\d{2}-\d{4}$"
NAME_PATTERN = r"^[^\W\d_]+(?:[ .'-]+[^\W\d_]+)*\.?$"
Day = Literal["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
PaymentMethod = Literal["cash", "credit_card", "debit_card"]


class LoginIn(BaseModel):
    email: str = Field(max_length=100)
    password: str = Field(max_length=72)


class PasswordChangeIn(BaseModel):
    current_password: str = Field(max_length=72)
    new_password: str = Field(min_length=10, max_length=72)

    @field_validator("new_password")
    @classmethod
    def fits_bcrypt(cls, value: str) -> str:
        if len(value.encode()) > 72:
            raise ValueError("Password is too long")
        return value


class ShiftDays(BaseModel):
    days_working: list[Day]
    start_time: time
    end_time: time

    @model_validator(mode="after")
    def ends_after_start(self):
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class EmployeeIn(BaseModel):
    ssn: str = Field(pattern=SSN_PATTERN)
    name: str = Field(max_length=100, pattern=NAME_PATTERN)
    email: EmailStr
    salary: float = Field(ge=0, le=999999.99)
    role: Literal["barista", "manager"] = "barista"
    days_working: list[Day] = []
    start_time: time | None = None
    end_time: time | None = None

    @model_validator(mode="after")
    def complete_shift(self):
        if self.days_working:
            if self.start_time is None or self.end_time is None:
                raise ValueError("start_time and end_time are required with days_working")
            if self.end_time <= self.start_time:
                raise ValueError("end_time must be after start_time")
        return self


class EmployeeUpdate(BaseModel):
    name: str | None = Field(None, max_length=100, pattern=NAME_PATTERN)
    email: EmailStr | None = None
    salary: float | None = Field(None, ge=0, le=999999.99)
    manager_ssn: str | None = Field(None, pattern=SSN_PATTERN)


class OrderItemIn(BaseModel):
    item_name: str = Field(max_length=100)
    quantity: int = Field(ge=1, le=20)


class CustomerIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr | None = None


class OrderIn(BaseModel):
    order_info: list[OrderItemIn] = Field(min_length=1, max_length=20)
    customer: CustomerIn


class PaymentIn(BaseModel):
    payment_method: PaymentMethod


class StatusIn(BaseModel):
    status: Literal["preparing", "completed", "cancelled"]


class RefillIn(BaseModel):
    item_name: str
    quantity: float = Field(gt=0, le=1_000_000)


class RestockRequestIn(RefillIn):
    note: str | None = Field(None, max_length=255)


class RestockReviewIn(BaseModel):
    action: Literal["approve", "reject", "fulfill"]


class PromotionIn(BaseModel):
    description: str = Field(min_length=1, max_length=255)
    discount: float = Field(gt=0, le=99.99)
    day: Day | None = None
    start_time: time | None = None
    end_time: time | None = None
    items: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def valid_window(self):
        if (self.start_time is None) != (self.end_time is None):
            raise ValueError("Provide both start_time and end_time, or neither")
        if self.start_time and self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class PromotionToggle(BaseModel):
    is_active: bool


class DietaryIn(BaseModel):
    is_gluten_free: bool | None
    is_vegan: bool | None
    contains_dairy: bool | None


class QuestionIn(BaseModel):
    question: str = Field(min_length=3, max_length=500)
