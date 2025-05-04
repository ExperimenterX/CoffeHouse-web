from pydantic import BaseModel, EmailStr, constr, condecimal, conint
from datetime import datetime
from typing import Optional, Literal, List
from datetime import time, datetime


SSN = constr(regex=r'^\d{3}-\d{2}-\d{4}$')


class MenuItemSchema(BaseModel):
    name: str
    type: str
    size: str
    price: float
    hot_or_cold: str

    class Config:
        orm_mode = True


class OrderSchema(BaseModel):
    timestamp: datetime
    total_amt: float
    payment_method: Literal["Cash", "Card"]
    prepared_by: str

    class Config:
        orm_mode = True

class BaristaOut(BaseModel):
    name: str
    ssn: str
    email: str
    salary: float
    days_working: List[str]
    start_time: time
    end_time: time

    class Config:
        orm_mode = True

class BaristaIn(BaseModel):
    ssn: str
    name: str
    email: str
    salary: float
    days_working: List[str]
    start_time: time 
    end_time: time

    class Config:
        from_attributes = True

class ManagerOut(BaseModel):
    name: str
    ssn: str
    ownership: float

    class Config:
        from_attributes = True

class InventoryOut(BaseModel):
    name: str
    unit: str
    price: float
    stock_quantity: int

    class Config:
        from_attributes = True

class SimpleReportParams(BaseModel):
    start_date: datetime
    end_date: datetime
    isVerbose: bool = False
    class Config:
        from_attributes = True

class VerboseReportParams(BaseModel):
    start_date: datetime
    end_date: datetime
    isVerbose: bool = True
    class Config:
        from_attributes = True

class InventoryIn(BaseModel):
    manager_ssn: str
    item_name: str
    quantity: int

    class Config:
        from_attributes = True

class OrderItem(BaseModel):
    item_name: str
    quantity: int

    class Config:
        from_attributes = True

class OrderIn(BaseModel):
    barista_ssn: str
    payment_method: Literal["Cash", "Card"]
    order_info: List[OrderItem]  # List of dictionaries with item name and 

    class Config:
        from_attributes = True

class Employee(BaseModel):
    ssn: str
    name: str
    email: EmailStr
    salary: float

    class Config:
        from_attributes = True

class SalesReportInfo(BaseModel):
    order_id: int
    timestamp: datetime
    total_amt: float
    payment_method: str
    prepared_by: str

    class Config:
        from_attributes = True

class SalesReportOut(BaseModel):
    report: list[SalesReportInfo]

    class Config:
        from_attributes = True

class RefillReportInfo(BaseModel):
    refill_id: int
    timestamp: datetime
    total_amt: float
    placed_by: str

    class Config:
        from_attributes = True

class RefillReportOut(BaseModel):
    report: list[RefillReportInfo]

    class Config:
        from_attributes = True

class BalanceReportInfo(BaseModel):
    type: str
    trans_id: int
    timestamp: datetime
    total_amt: float
    balance: float

    class Config:
        from_attributes = True

class BalanceReportOut(BaseModel):
    report: list[BalanceReportInfo]

    class Config:
        from_attributes = True

class Manager(BaseModel):
    ssn: SSN
    ownership: condecimal(max_digits=5, decimal_places=2, ge=0, le=100)

    class Config:
        from_attributes = True


class Barista(BaseModel):
    ssn: SSN
    start_time: time
    end_time: time

    class Config:
        from_attributes = True


class Day(BaseModel):
    barista_ssn: SSN
    day: str

    class Config:
        from_attributes = True


class CustomerOrders(BaseModel):
    order_id: int
    menu_item: constr(max_length=50)
    item_quant: conint(gt=0)

    class Config:
        from_attributes = True


class Promotion(BaseModel):
    promo_id: int
    discount: condecimal(max_digits=4, decimal_places=2, ge=0, le=100)
    day: str
    description: str

    class Config:
        from_attributes = True


class PromoWindow(BaseModel):
    promo_id: int
    start_time: time
    end_time: time
    day: str

    class Config:
        from_attributes = True


class PromotedMenuItems(BaseModel):
    promo_id: int
    name: str

    class Config:
        from_attributes = True


class Recipe(BaseModel):
    recipe_id: int
    recipe_name: str
    description: str

    class Config:
        from_attributes = True


class RecipeSteps(BaseModel):
    recipe_id: int
    step_name: Optional[str]
    procedure: Optional[str]
    position: int

    class Config:
        from_attributes = True


class Inventory(BaseModel):
    name: str
    unit: str
    price: condecimal(max_digits=6, decimal_places=2, ge=0)
    stock_quantity: int

    class Config:
        from_attributes = True


class RecipeIngredients(BaseModel):
    inventory_name: str
    recipe_id: int
    quantity: condecimal(ge=0)

    class Config:
        from_attributes = True


class Refill(BaseModel):
    refill_id: int
    timestamp: time
    total_amt: condecimal(max_digits=7, decimal_places=2)
    placed_by: SSN

    class Config:
        from_attributes = True


class Restocks(BaseModel):
    inventory_name: str
    refill_id: int
    refill_quant: int

    class Config:
        from_attributes = True


class Transactions(BaseModel):
    trans_id: Optional[int]
    timestamp: Optional[datetime]
    type: Literal['order', 'refill']
    balance: condecimal(max_digits=7, decimal_places=2) = 0.00

    class Config:
        from_attributes = True


class OrderUpdate(BaseModel):
    trans_id: int
    order_id: int

    class Config:
        from_attributes = True


class RefillUpdate(BaseModel):
    trans_id: int
    refill_id: int

    class Config:
        from_attributes = True
