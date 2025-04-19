from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import recipe_steps_repo
from app.schemas.recipe_steps import RecipeStepsCreate

async def list_all(db: AsyncSession):
    return await recipe_steps_repo.get_all(db)

async def get_one(db: AsyncSession, id_: str):
    return await recipe_steps_repo.get_by_id(db, id_)

async def create_one(db: AsyncSession, data: RecipeStepsCreate):
    return await recipe_steps_repo.create(db, data)

async def delete_one(db: AsyncSession, id_: str):
    return await recipe_steps_repo.delete(db, id_)