from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core import security
from app.db.models.models import Account, Barista, Employee, Manager
from app.services import schedules
from app.services.common import get_or_404


def role_of(db: Session, ssn: str) -> str | None:
    if db.get(Manager, ssn):
        return "manager"
    if db.get(Barista, ssn):
        return "barista"
    return None


def list_baristas(db: Session) -> list[dict]:
    shifts = schedules.current_shifts(db)
    query = (
        db.query(Employee, Account.account_id)
        .join(Barista, Barista.ssn == Employee.ssn)
        .outerjoin(Account, Account.employee_ssn == Employee.ssn)
        .order_by(Employee.name)
    )
    names = dict(db.query(Employee.ssn, Employee.name).all())
    result = []
    for employee, account_id in query:
        mine = shifts.get(employee.ssn, [])
        times = {(s["start_time"], s["end_time"]) for s in mine}
        start, end = times.pop() if len(times) == 1 else (None, None)
        result.append({
            "ssn": employee.ssn,
            "name": employee.name,
            "email": employee.email,
            "salary": float(employee.salary or 0),
            "is_active": employee.is_active,
            "has_account": account_id is not None,
            "manager_ssn": employee.manager_ssn,
            "manager_name": names.get(employee.manager_ssn),
            "days_working": [s["day"] for s in mine],
            "start_time": start,
            "end_time": end,
            "shifts": mine,
        })
    return result


def list_managers(db: Session) -> list[dict]:
    query = (
        db.query(Employee, Manager.ownership)
        .join(Manager, Manager.ssn == Employee.ssn)
        .filter(Employee.is_active)
        .order_by(Employee.name)
    )
    return [
        {"ssn": e.ssn, "name": e.name, "email": e.email, "ownership": float(share or 0)}
        for e, share in query
    ]


def _email_taken(db: Session, email: str, except_ssn: str | None = None) -> bool:
    query = db.query(Employee.ssn).filter(func.lower(Employee.email) == email.lower())
    if except_ssn:
        query = query.filter(Employee.ssn != except_ssn)
    return query.first() is not None


def set_temporary_password(db: Session, ssn: str) -> str:
    """Create or reset a login. The plain password is returned once and never stored."""
    password = security.temporary_password()
    account = db.query(Account).filter(Account.employee_ssn == ssn).first()
    if account is None:
        account = Account(employee_ssn=ssn, token_version=1)
        db.add(account)
    else:
        account.token_version += 1  # signs out existing sessions
    account.password_hash = security.hash_password(password)
    account.must_change_password = True
    return password


def enroll(db: Session, manager: Employee, data: dict) -> dict:
    if db.get(Employee, data["ssn"]):
        raise HTTPException(409, "An employee with this SSN already exists")
    if _email_taken(db, data["email"]):
        raise HTTPException(409, "An employee with this email already exists")

    db.add(Employee(
        ssn=data["ssn"], name=data["name"], email=data["email"], salary=data["salary"],
        manager_ssn=manager.ssn, is_active=True,
    ))
    db.flush()
    if data["role"] == "manager":
        # Ownership is a business decision and is not redistributed automatically.
        db.add(Manager(ssn=data["ssn"], ownership=0))
    else:
        db.add(Barista(ssn=data["ssn"]))
        db.flush()
        schedules.apply_schedule(
            db, data["ssn"], {d: (data["start_time"], data["end_time"]) for d in data["days_working"]}
        )
    db.flush()
    password = set_temporary_password(db, data["ssn"])
    db.commit()
    return {"ssn": data["ssn"], "email": data["email"], "temporary_password": password}


def reset_credentials(db: Session, manager: Employee, ssn: str) -> dict:
    employee = get_or_404(db, Employee, ssn, "Employee")
    if not employee.is_active:
        raise HTTPException(409, "Employee is deactivated")
    if ssn == manager.ssn:
        raise HTTPException(409, "Use 'change password' for your own account")
    password = set_temporary_password(db, ssn)
    db.commit()
    return {"ssn": ssn, "email": employee.email, "temporary_password": password}


def update(db: Session, ssn: str, changes: dict) -> dict:
    employee = get_or_404(db, Employee, ssn, "Employee")
    if changes.get("email") and _email_taken(db, changes["email"], except_ssn=ssn):
        raise HTTPException(409, "An employee with this email already exists")
    if changes.get("manager_ssn"):
        target = changes["manager_ssn"]
        if not db.get(Manager, target):
            raise HTTPException(400, "manager_ssn must belong to a manager")
        seen = {ssn}
        while target:
            if target in seen:
                raise HTTPException(400, "That would create a reporting cycle")
            seen.add(target)
            target = db.get(Employee, target).manager_ssn
    for key, value in changes.items():
        # manager_ssn may be cleared with null; the other fields may not.
        if value is not None or key == "manager_ssn":
            setattr(employee, key, value)
    db.commit()
    return {"ssn": ssn, "updated": sorted(changes)}


def deactivate(db: Session, manager: Employee, ssn: str) -> dict:
    """Soft delete: order, refill and schedule history keep pointing at the employee."""
    employee = get_or_404(db, Employee, ssn, "Employee")
    if ssn == manager.ssn:
        raise HTTPException(409, "You cannot deactivate yourself")
    share = db.get(Manager, ssn)
    if share and share.ownership:
        raise HTTPException(409, "A manager who holds ownership cannot be deactivated")
    employee.is_active = False
    if db.get(Barista, ssn):
        schedules.apply_schedule(db, ssn, {})
    db.query(Account).filter(Account.employee_ssn == ssn).delete()
    db.query(Employee).filter(Employee.manager_ssn == ssn).update({"manager_ssn": manager.ssn})
    db.commit()
    return {"ssn": ssn, "is_active": False}
