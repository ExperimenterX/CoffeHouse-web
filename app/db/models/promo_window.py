from sqlalchemy import Column, Integer, Time, String, ForeignKey
from app.db.database import Base

class PromoWindow(Base):
    __tablename__ = "promo_window"

    promo_id = Column(Integer, ForeignKey("promotion.promo_id"), primary_key=True)
    start_time = Column(Time)
    end_time = Column(Time)
    day = Column(String(10))