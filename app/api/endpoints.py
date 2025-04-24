# Combined FastAPI endpoints for all entities
from fastapi import APIRouter
from app.services.services import get_menu_items

router = APIRouter()

@router.get("/test")
async def test():
    return {"message": "API is working"}

@router.get("/menuitems")
async def get_menu_items_from_db():
    return get_menu_items()