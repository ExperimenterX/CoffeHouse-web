from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

# The session time zone is the shop's, so CURRENT_TIMESTAMP, "today" and
# "this month" all mean the same thing in SQL and in Python.
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"options": f"-c timezone={settings.SHOP_TIMEZONE}"},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()  # rolls back anything a service did not commit
