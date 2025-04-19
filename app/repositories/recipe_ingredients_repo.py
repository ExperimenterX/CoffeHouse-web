from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models.recipe_ingredients import RecipeIngredients
from app.schemas.recipe_ingredients import RecipeIngredientsCreate

async def get_all(db: AsyncSession):
    result = await db.execute(select(RecipeIngredients))
    return result.scalars().all()

async def get_by_id(db: AsyncSession, id_: str):
    return await db.get(RecipeIngredients, id_)

async def create(db: AsyncSession, item: RecipeIngredientsCreate):
    db_item = RecipeIngredients(**item.dict())
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item

async def delete(db: AsyncSession, id_: str):
    db_item = await db.get(RecipeIngredients, id_)
    if db_item:
        await db.delete(db_item)
        await db.commit()
    return db_item