from sqlalchemy import Column, String, Float, Integer, DateTime, Enum
from sqlalchemy.ext.declarative import declarative_base
import enum

Base = declarative_base()

class MenuItem(Base):
    __tablename__ = "menuitem"

    name = Column(String, primary_key=True ,nullable=False)
    type = Column(String, nullable=False)
    size = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    hot_or_cold = Column(String, nullable=False)


class PaymentMethodEnum(enum.Enum):
    Cash = "Cash"
    Card = "Card"

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=False)
    total_amt = Column(Float, nullable=False)
    payment_method = Column(Enum(PaymentMethodEnum), nullable=False)
    prepared_by = Column(String, nullable=False)


# create all models according to the database schema