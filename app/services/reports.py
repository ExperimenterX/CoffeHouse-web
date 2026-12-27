"""Manager reports. Aggregation happens in PostgreSQL (database/migrations/002)."""
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.services.common import rows, shop_now
from app.services.schedules import check_range


def _numbers(row: dict) -> dict:
    return {k: float(v) if isinstance(v, Decimal) else v for k, v in row.items()}


def current_month(db: Session) -> dict:
    return _numbers(rows(db, "SELECT * FROM report_current_month()")[0])


def dashboard(db: Session) -> dict:
    today = shop_now().date()
    start = today.replace(day=1)
    params = {"start": start, "end": today}
    return {
        "start_date": start,
        "end_date": today,
        "summary": current_month(db),
        "items": [_numbers(r) for r in rows(db, "SELECT * FROM report_item_sales(:start, :end)", **params)],
        "discounts": [_numbers(r) for r in rows(db, "SELECT * FROM report_discounts(:start, :end)", **params)],
    }


def summary(db: Session, start: date, end: date) -> dict:
    check_range(start, end)
    return _numbers(rows(db, "SELECT * FROM report_sales_summary(:start, :end)", start=start, end=end)[0])


def sales(db: Session, start: date, end: date) -> list[dict]:
    check_range(start, end)
    return [_numbers(r) for r in rows(db, """
        SELECT o.order_id, o.paid_at AS timestamp, o.total_amt, o.payment_method, o.status,
               e.name AS prepared_by
        FROM orders o LEFT JOIN employee e ON e.ssn = o.prepared_by
        WHERE o.paid_at >= :start AND o.paid_at < CAST(:end AS date) + 1
        ORDER BY o.paid_at, o.order_id
    """, start=start, end=end)]


def refills(db: Session, start: date, end: date) -> list[dict]:
    check_range(start, end)
    return [_numbers(r) for r in rows(db, """
        SELECT r.refill_id, r.timestamp, r.total_amt, e.name AS placed_by
        FROM refill r LEFT JOIN employee e ON e.ssn = r.placed_by
        WHERE r.timestamp >= :start AND r.timestamp < CAST(:end AS date) + 1
        ORDER BY r.timestamp, r.refill_id
    """, start=start, end=end)]


def balance(db: Session, start: date, end: date) -> list[dict]:
    check_range(start, end)
    return [_numbers(r) for r in rows(db, """
        SELECT trans_id, type, timestamp, amount, balance
        FROM transactions
        WHERE timestamp >= :start AND timestamp < CAST(:end AS date) + 1
        ORDER BY trans_id DESC
    """, start=start, end=end)]
