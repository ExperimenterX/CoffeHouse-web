from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import employee_repo
from app.schemas.employee import EmployeeCreate

async def list_all(db: AsyncSession):
    return await employee_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await employee_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: EmployeeCreate):
    return await employee_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await employee_repo.delete(db, id_)