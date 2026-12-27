from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings


def shop_now() -> datetime:
    """Current wall-clock time at the shop, naive to match TIMESTAMP columns."""
    return datetime.now(ZoneInfo(settings.SHOP_TIMEZONE)).replace(tzinfo=None)


def get_or_404(db: Session, model, key, label: str, lock: bool = False):
    row = db.get(model, key, with_for_update=lock or None, populate_existing=lock)
    if row is None:
        raise HTTPException(404, f"{label} not found")
    return row


def rows(db: Session, sql: str, **params) -> list[dict]:
    return [dict(r) for r in db.execute(text(sql), params).mappings()]
