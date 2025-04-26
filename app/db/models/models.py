from sqlalchemy import (
    # Table organization
    Column, ForeignKey, CheckConstraint, PrimaryKeyConstraint, 
    # Data types
    String, Float, Integer, DateTime, Enum, Numeric, Time
    )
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

class CustomerOrder(Base):
    __tablename__ = "customer_orders"

    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    menu_item = Column(String(50), ForeignKey('menuitem.name'), nullable=False)
    item_quant = Column(Integer, nullable=False)

    __table_args__ = (
        CheckConstraint('item_quant > 0', name='check_item_quant_positive'),
        PrimaryKeyConstraint('order_id', 'menu_item', name='pk_customer_orders')
    )
# create all models according to the database schema

# Employee subarea
class Employee(Base):
    __tablename__ = "employee"

    ssn = Column(String(11), primary_key=True, nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    salary = Column(Numeric(8,2))

    __table_args__ = (
        CheckConstraint("ssn ~ '^[0-9]{3}-[0-9]{2}-[0-9]{4}$'", name="check_ssn_format"),
        CheckConstraint("email ~* '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$'", name="check_email_format")
    )

class Manager(Base):
    __tablename__ = "manager"

    ssn = Column(String(11), ForeignKey('employee.ssn'), primary_key=True)
    ownership = Column(Numeric(5, 2), nullable=True)

    __table_args__ = (
        CheckConstraint("ownership >= 0 AND ownership <= 100", name="check_ownership_range")
    )

class Barista(Base):
    __tablename__ = "barista"

    ssn = Column(String(11), ForeignKey('employee.ssn'), primary_key=True)
    start_time = Column(Time, nullable=True)
    end_time = Column(Time, nullable=True)

    __table_args__ = (
        CheckConstraint("barista_level >= 1 AND barista_level <= 5", name="check_barista_level_range")
    )

class Day(Base):
    __tablename__ = "day"

    barista_ssn = Column(String(11), ForeignKey('barista.ssn'), primary_key=True)
    day = Column(String(10), primary_key=True)