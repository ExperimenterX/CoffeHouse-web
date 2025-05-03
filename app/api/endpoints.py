# Combined FastAPI endpoints for all entities
from fastapi import APIRouter
from app.services.services import get_menu_items, get_baristas, get_managers
from app.db.schemas.schemas import BaristaOut, ManagerOut
from app.services.services import create_barista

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

@router.post("/baristas")
async def hire_employee(employee_data: BaristaOut):
    return hire_employee(employee_data)

# @router.delete("/baristas/{barista_id}")
# async def delete_barista(barista_id: int):
#     return delete_barista_by_id(barista_id)

