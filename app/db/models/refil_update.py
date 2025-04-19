from sqlalchemy import Column, Integer, ForeignKey
from app.db.database import Base

class RefilUpdate(Base):
    __tablename__ = "refil_update"

    trans_id = Column(Integer, ForeignKey("transactions.trans_id"), primary_key=True)
    refill_id = Column(Integer, ForeignKey("refill.refill_id"))