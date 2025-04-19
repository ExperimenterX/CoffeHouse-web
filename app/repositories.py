# Combined repository logic for all entities
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models.menu_item import MenuItem

async def get_all_menu_items(db: AsyncSession):
    result = await db.execute(select(MenuItem))
    return result.scalars().all()
