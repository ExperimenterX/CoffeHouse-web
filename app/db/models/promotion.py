from sqlalchemy import Column, Integer, Numeric, String, Text
from app.db.database import Base

class Promotion(Base):
    __tablename__ = "promotion"

    promo_id = Column(Integer, primary_key=True)
    discount = Column(Numeric(4,2))
    day = Column(String(10))
    description = Column(Text)