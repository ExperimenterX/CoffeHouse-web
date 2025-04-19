from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import promoted_menu_items_repo
from app.schemas.promoted_menu_items import PromotedMenuItemsCreate

async def list_all(db: AsyncSession):
    return await promoted_menu_items_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await promoted_menu_items_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: PromotedMenuItemsCreate):
    return await promoted_menu_items_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await promoted_menu_items_repo.delete(db, id_)