from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models.recipe_steps import RecipeSteps
from app.schemas.recipe_steps import RecipeStepsCreate

async def get_all(db: AsyncSession):
    result = await db.execute(select(RecipeSteps))
    return result.scalars().all()

async def get_by_id(db: AsyncSession, id_: str):
    return await db.get(RecipeSteps, id_)

async def create(db: AsyncSession, item: RecipeStepsCreate):
    db_item = RecipeSteps(**item.dict())
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item

async def delete(db: AsyncSession, id_: str):
    db_item = await db.get(RecipeSteps, id_)
    if db_item:
        await db.delete(db_item)
        await db.commit()
    return db_item