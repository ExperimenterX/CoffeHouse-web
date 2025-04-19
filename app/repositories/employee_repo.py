from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models.employee import Employee
from app.schemas.employee import EmployeeCreate

async def get_all(db: AsyncSession):
    result = await db.execute(select(Employee))
    return result.scalars().all()

async def get_by_id(db: AsyncSession, id_: str):
    return await db.get(Employee, id_)

async def create(db: AsyncSession, item: EmployeeCreate):
    db_item = Employee(**item.dict())
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item

async def delete(db: AsyncSession, id_: str):
    db_item = await db.get(Employee, id_)
    if db_item:
        await db.delete(db_item)
        await db.commit()
    return db_item