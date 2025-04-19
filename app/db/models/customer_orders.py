from sqlalchemy import Column, Integer, String, ForeignKey
from app.db.database import Base

class CustomerOrder(Base):
    __tablename__ = "customer_orders"

    order_id = Column(Integer, ForeignKey("orders.order_id"), primary_key=True)
    menu_item = Column(String(50), ForeignKey("menuItem.name"), primary_key=True)
    item_quant = Column(Integer)