from sqlalchemy import Column, Text, Integer, Numeric, ForeignKey
from app.db.database import Base

class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"

    inventory_name = Column(Text, ForeignKey("inventory.name"), primary_key=True)
    recipe_id = Column(Integer, ForeignKey("recipe.recipe_id"), primary_key=True)
    quantity = Column(Numeric)