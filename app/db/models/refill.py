from sqlalchemy import Column, Integer, TIMESTAMP, Numeric, String, ForeignKey, func
from app.db.database import Base

class Refill(Base):
    __tablename__ = "refill"

    refill_id = Column(Integer, primary_key=True)
    timestamp = Column(TIMESTAMP, server_default=func.now())
    total_amt = Column(Numeric(7, 2))
    placed_by = Column(String(11), ForeignKey("manager.ssn"))