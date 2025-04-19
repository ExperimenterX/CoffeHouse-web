from sqlalchemy import Column, Numeric, ForeignKey, String
from app.db.database import Base

class Manager(Base):
    __tablename__ = "manager"

    ssn = Column(String(11), ForeignKey("employee.ssn"), primary_key=True)
    ownership = Column(Numeric(5, 2))