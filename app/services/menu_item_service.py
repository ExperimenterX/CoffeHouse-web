from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import menu_item_repo
from app.schemas.menu_item import MenuItemCreate

async def list_all(db: AsyncSession):
    return await menu_item_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await menu_item_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: MenuItemCreate):
    return await menu_item_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await menu_item_repo.delete(db, id_)