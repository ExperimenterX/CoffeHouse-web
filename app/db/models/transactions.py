from sqlalchemy import Column, Integer, String, TIMESTAMP, func
from app.db.database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    trans_id = Column(Integer, primary_key=True)
    timestamp = Column(TIMESTAMP, server_default=func.now())
    type = Column(String(20))