from sqlalchemy import Column, String, Numeric
from app.db.database import Base

class MenuItem(Base):
    __tablename__ = "menuItem"

    name = Column(String(100), primary_key=True)
    type = Column(String(50))
    size = Column(String(10))
    price = Column(Numeric)
    hot_or_cold = Column(String(10))