from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import customer_orders_repo
from app.schemas.customer_orders import CustomerOrdersCreate

async def list_all(db: AsyncSession):
    return await customer_orders_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await customer_orders_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: CustomerOrdersCreate):
    return await customer_orders_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await customer_orders_repo.delete(db, id_)