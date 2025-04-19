from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, TIMESTAMP, func
from app.db.database import Base

class Order(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(TIMESTAMP, server_default=func.now())
    total_amt = Column(Numeric)
    payment_method = Column(String(15))
    prepared_by = Column(String(11), ForeignKey("barista.ssn"))