from sqlalchemy import Column, Integer, Text, ForeignKey
from app.db.database import Base

class RecipeStep(Base):
    __tablename__ = "recipe_steps"

    recipe_id = Column(Integer, ForeignKey("recipe.recipe_id"), primary_key=True)
    step_name = Column(Text)
    procedure = Column(Text)
    position = Column(Integer, primary_key=True)