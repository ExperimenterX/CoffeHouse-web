from datetime import date, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.db.models.models import Barista, Employee, ShiftSchedule
from app.services.common import get_or_404, rows, shop_now

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MAX_RANGE = timedelta(days=366)


def current_shifts(db: Session, ssn: str | None = None) -> dict[str, list[dict]]:
    query = db.query(ShiftSchedule).filter(ShiftSchedule.effective_to.is_(None))
    if ssn:
        query = query.filter(ShiftSchedule.barista_ssn == ssn)
    found: dict[str, list[dict]] = {}
    for s in sorted(query, key=lambda s: WEEKDAYS.index(s.day_of_week)):
        found.setdefault(s.barista_ssn, []).append(
            {"day": s.day_of_week, "start_time": s.start_time, "end_time": s.end_time}
        )
    return found


def apply_schedule(db: Session, ssn: str, shifts: dict[str, tuple]) -> None:
    """Replace the weekly schedule from today on, keeping earlier periods for hour totals."""
    today = shop_now().date()
    current = {
        s.day_of_week: s
        for s in db.query(ShiftSchedule)
        .filter(ShiftSchedule.barista_ssn == ssn, ShiftSchedule.effective_to.is_(None))
        .with_for_update()
    }
    for day, row in current.items():
        if shifts.get(day) == (row.start_time, row.end_time):
            continue
        if row.effective_from >= today:
            db.delete(row)  # never covered a past date
        else:
            row.effective_to = today
    db.flush()
    for day, (start, end) in shifts.items():
        row = current.get(day)
        if row is None or (row.start_time, row.end_time) != (start, end):
            db.add(ShiftSchedule(
                barista_ssn=ssn, day_of_week=day, start_time=start, end_time=end, effective_from=today
            ))


def update_schedule(db: Session, ssn: str, days: list[str], start, end) -> dict:
    get_or_404(db, Barista, ssn, "Barista")
    if not db.get(Employee, ssn).is_active:
        raise HTTPException(409, "Employee is deactivated")
    apply_schedule(db, ssn, {day: (start, end) for day in days})
    db.commit()
    return {"ssn": ssn, "shifts": current_shifts(db, ssn).get(ssn, [])}


def check_range(start: date, end: date) -> None:
    if end < start:
        raise HTTPException(400, "end_date must be on or after start_date")
    if end - start > MAX_RANGE:
        raise HTTPException(400, "Date range is limited to one year")


def assigned_hours(db: Session, start: date, end: date, ssn: str | None = None) -> list[dict]:
    check_range(start, end)
    result = rows(db, "SELECT * FROM report_assigned_hours(:start, :end)", start=start, end=end)
    if ssn:
        result = [r for r in result if r["ssn"] == ssn]
    return [{**r, "hours": float(r["hours"])} for r in result]


def on_shift(db: Session) -> list[str]:
    """Names only: this is shown publicly."""
    now = shop_now()
    query = (
        db.query(Employee.name)
        .join(ShiftSchedule, ShiftSchedule.barista_ssn == Employee.ssn)
        .filter(
            Employee.is_active,
            ShiftSchedule.effective_to.is_(None),
            ShiftSchedule.day_of_week == now.strftime("%A"),
            ShiftSchedule.start_time <= now.time(),
            ShiftSchedule.end_time > now.time(),
        )
        .order_by(Employee.name)
    )
    return [name for (name,) in query]
