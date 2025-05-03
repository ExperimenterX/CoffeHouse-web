from sqlalchemy import Column, String, Float, Integer, DateTime, Enum, ForeignKey, Time, CheckConstraint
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

class Employee(Base):
    __tablename__ = "employee"

    ssn = Column(String(11), primary_key=True, nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    salary = Column(Float)

class Barista(Base):
    __tablename__ = "barista"

    ssn = Column(String(11), ForeignKey("employee.ssn"), primary_key=True, nullable=False)
    start_time = Column(Time, nullable=True)
    end_time = Column(Time, nullable=True)

class Manager(Base):
    __tablename__ = "manager"

    ssn = Column(String(11), ForeignKey("employee.ssn"), primary_key=True, nullable=False)
    ownership = Column(Float, CheckConstraint("ownership >= 0 AND ownership <= 100"), nullable=True)

# create all models according to the database schema