# Combined FastAPI endpoints for all entities
from fastapi import APIRouter
from app.services.services import (
    get_menu_items, get_baristas, get_managers, 
    hire_employee, refill, get_inventory, place_customer_orders
)
from app.db.schemas.schemas import BaristaOut, BaristaIn, ManagerOut, InventoryOut, InventoryIn, OrderIn

router = APIRouter()

@router.get("/test")
async def test():
    return {"message": "API is working"}

@router.get("/menuitems")
async def get_menu_items_from_db():
    return get_menu_items()

@router.get("/baristas", response_model=list[BaristaOut])
async def get_baristas_from_db():
    return get_baristas()

@router.get("/managers",response_model=list[ManagerOut])
async def get_managers_from_db():
    return get_managers()

@router.get("/inventory",response_model=list[InventoryOut])
async def get_inventory_from_db():
    return get_inventory()

@router.post("/baristas")
async def hire_employee_in_db(employee_data: BaristaIn):
    return hire_employee(employee_data.model_dump())

@router.post("/refill")
async def refill_db(refill_data: InventoryIn):
    return refill(refill_data.model_dump())

@router.post("/order")
async def create_order(order_data: OrderIn):
    return place_customer_orders(order_data.model_dump())

# @router.delete("/baristas/{barista_id}")
# async def delete_barista(barista_id: int):
#     return delete_barista_by_id(barista_id)