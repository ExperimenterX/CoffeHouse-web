from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import manager_repo
from app.schemas.manager import ManagerCreate

async def list_all(db: AsyncSession):
    return await manager_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await manager_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: ManagerCreate):
    return await manager_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await manager_repo.delete(db, id_)