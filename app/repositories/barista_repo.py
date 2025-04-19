from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models.barista import Barista
from app.schemas.barista import BaristaCreate

async def get_all(db: AsyncSession):
    result = await db.execute(select(Barista))
    return result.scalars().all()

async def get_by_id(db: AsyncSession, id_: str):
    return await db.get(Barista, id_)

async def create(db: AsyncSession, item: BaristaCreate):
    db_item = Barista(**item.dict())
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item

async def delete(db: AsyncSession, id_: str):
    db_item = await db.get(Barista, id_)
    if db_item:
        await db.delete(db_item)
        await db.commit()
    return db_item