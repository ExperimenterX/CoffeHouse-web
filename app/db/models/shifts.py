from sqlalchemy import Column, String, ForeignKey
from app.db.database import Base

class Day(Base):
    __tablename__ = "day"

    barista_ssn = Column(String(11), ForeignKey("barista.ssn"), primary_key=True)
    day = Column(String(10), primary_key=True)