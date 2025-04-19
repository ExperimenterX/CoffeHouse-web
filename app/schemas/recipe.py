from pydantic import BaseModel, ConfigDict
from typing import Optional

class RecipeBase(BaseModel):
    recipe_name: str
    description: Optional[str]

class RecipeCreate(RecipeBase):
    pass

class RecipeRead(RecipeBase):
    recipe_id: int
    model_config = ConfigDict(from_attributes=True)