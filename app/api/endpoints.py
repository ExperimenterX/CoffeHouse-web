# Combined FastAPI endpoints for all entities
from fastapi import APIRouter

router = APIRouter()

@router.get("/test")
async def test():
    return {"message": "API is working"}
