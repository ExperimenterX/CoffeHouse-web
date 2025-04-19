from sqlalchemy import Column, Integer, Text, ForeignKey
from app.db.database import Base

class PromotedMenuItem(Base):
    __tablename__ = "promoted_menu_items"

    promo_id = Column(Integer, ForeignKey("promotion.promo_id"), primary_key=True)
    name = Column(Text, ForeignKey("menuItem.name"), primary_key=True)