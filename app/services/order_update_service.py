from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import order_update_repo
from app.schemas.order_update import OrderUpdateCreate

async def list_all(db: AsyncSession):
    return await order_update_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await order_update_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: OrderUpdateCreate):
    return await order_update_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await order_update_repo.delete(db, id_)