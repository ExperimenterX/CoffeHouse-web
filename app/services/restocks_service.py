from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import restocks_repo
from app.schemas.restocks import RestocksCreate

async def list_all(db: AsyncSession):
    return await restocks_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await restocks_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: RestocksCreate):
    return await restocks_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await restocks_repo.delete(db, id_)