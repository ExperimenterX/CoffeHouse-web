from sqlalchemy import Column, Integer, Text, ForeignKey
from app.db.database import Base

class Recipe(Base):
    __tablename__ = "recipe"

    recipe_id = Column(Integer, primary_key=True)
    recipe_name = Column(Text, ForeignKey("menuItem.name"))
    description = Column(Text)