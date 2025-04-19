from sqlalchemy import Column, String, Numeric
from app.db.database import Base

class Employee(Base):
    __tablename__ = "employee"

    ssn = Column(String(11), primary_key=True, unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    salary = Column(Numeric(8, 2))