from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import recipe_ingredients_repo
from app.schemas.recipe_ingredients import RecipeIngredientsCreate

async def list_all(db: AsyncSession):
    return await recipe_ingredients_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await recipe_ingredients_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: RecipeIngredientsCreate):
    return await recipe_ingredients_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await recipe_ingredients_repo.delete(db, id_)