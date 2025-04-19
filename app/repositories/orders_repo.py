from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models.orders import Orders
from app.schemas.orders import OrdersCreate

async def get_all(db: AsyncSession):
    result = await db.execute(select(Orders))
    return result.scalars().all()

async def get_by_id(db: AsyncSession, id_: str):
    return await db.get(Orders, id_)

async def create(db: AsyncSession, item: OrdersCreate):
    db_item = Orders(**item.dict())
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item

async def delete(db: AsyncSession, id_: str):
    db_item = await db.get(Orders, id_)
    if db_item:
        await db.delete(db_item)
        await db.commit()
    return db_item