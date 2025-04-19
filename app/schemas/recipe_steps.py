from pydantic import BaseModel, ConfigDict

class RecipeStepBase(BaseModel):
    step_name: str
    procedure: str
    position: int

class RecipeStepCreate(RecipeStepBase):
    recipe_id: int

class RecipeStepRead(RecipeStepBase):
    recipe_id: int
    model_config = ConfigDict(from_attributes=True)