from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import transactions_repo
from app.schemas.transactions import TransactionsCreate

async def list_all(db: AsyncSession):
    return await transactions_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await transactions_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: TransactionsCreate):
    return await transactions_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await transactions_repo.delete(db, id_)