from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import inventory_repo
from app.schemas.inventory import InventoryCreate

async def list_all(db: AsyncSession):
    return await inventory_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await inventory_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: InventoryCreate):
    return await inventory_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await inventory_repo.delete(db, id_)