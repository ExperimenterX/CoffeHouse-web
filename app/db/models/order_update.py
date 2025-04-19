from sqlalchemy import Column, Integer, ForeignKey
from app.db.database import Base

class OrderUpdate(Base):
    __tablename__ = "order_update"

    trans_id = Column(Integer, ForeignKey("transactions.trans_id"), primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))