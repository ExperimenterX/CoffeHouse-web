from sqlalchemy import Column, Time, ForeignKey, String
from app.db.database import Base

class Barista(Base):
    __tablename__ = "barista"

    ssn = Column(String(11), ForeignKey("employee.ssn"), primary_key=True)
    start_time = Column(Time)
    end_time = Column(Time)