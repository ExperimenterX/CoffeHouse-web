from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import refill_repo
from app.schemas.refill import RefillCreate

async def list_all(db: AsyncSession):
    return await refill_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await refill_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: RefillCreate):
    return await refill_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await refill_repo.delete(db, id_)