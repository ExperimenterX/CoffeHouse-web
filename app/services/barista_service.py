from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import barista_repo
from app.schemas.barista import BaristaCreate

async def list_all(db: AsyncSession):
    return await barista_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await barista_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: BaristaCreate):
    return await barista_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await barista_repo.delete(db, id_)