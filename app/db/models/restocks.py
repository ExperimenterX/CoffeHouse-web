from sqlalchemy import Column, Integer, String, ForeignKey
from app.db.database import Base

class Restock(Base):
    __tablename__ = "restocks"

    inventory_name = Column(String(100), ForeignKey("inventory.name"), primary_key=True)
    refill_id = Column(Integer, ForeignKey("refill.refill_id"), primary_key=True)
    refill_quant = Column(Integer)