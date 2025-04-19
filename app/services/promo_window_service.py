from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import promo_window_repo
from app.schemas.promo_window import PromoWindowCreate

async def list_all(db: AsyncSession):
    return await promo_window_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await promo_window_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: PromoWindowCreate):
    return await promo_window_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await promo_window_repo.delete(db, id_)