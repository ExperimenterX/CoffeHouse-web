from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.models.models import OrderUpdate, RefillUpdate, Transaction


def record(db: Session, type_: str, amount: Decimal, *, order_id=None, refill_id=None) -> Transaction:
    """Append a signed ledger entry inside the caller's database transaction."""
    # Serialises ledger writers so two entries never build on the same balance.
    db.execute(text("SELECT pg_advisory_xact_lock(hashtext('coffeehouse_ledger'))"))
    latest = db.query(Transaction).order_by(Transaction.trans_id.desc()).first()
    balance = (latest.balance if latest else Decimal(0)) + amount
    if balance < 0:
        raise HTTPException(409, "Insufficient shop balance")

    entry = Transaction(type=type_, amount=amount, balance=balance)
    db.add(entry)
    db.flush()
    if order_id is not None:
        db.add(OrderUpdate(trans_id=entry.trans_id, order_id=order_id))
    else:
        db.add(RefillUpdate(trans_id=entry.trans_id, refill_id=refill_id))
    db.flush()
    return entry
