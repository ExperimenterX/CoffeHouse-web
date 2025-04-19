from sqlalchemy import Column, Text, String, Numeric, Integer
from app.db.database import Base

class Inventory(Base):
    __tablename__ = "inventory"

    name = Column(Text, primary_key=True)
    unit = Column(String(20))
    price = Column(Numeric(6, 2))
    stock_quantity = Column(Integer)