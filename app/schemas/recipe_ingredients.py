from pydantic import BaseModel, ConfigDict

class RecipeIngredientBase(BaseModel):
    quantity: float

class RecipeIngredientCreate(RecipeIngredientBase):
    recipe_id: int
    inventory_name: str

class RecipeIngredientRead(RecipeIngredientBase):
    recipe_id: int
    inventory_name: str
    model_config = ConfigDict(from_attributes=True)