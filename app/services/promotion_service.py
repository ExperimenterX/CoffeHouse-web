from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import promotion_repo
from app.schemas.promotion import PromotionCreate

async def list_all(db: AsyncSession):
    return await promotion_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await promotion_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: PromotionCreate):
    return await promotion_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await promotion_repo.delete(db, id_)