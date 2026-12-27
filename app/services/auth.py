from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core import security
from app.core.ratelimit import RateLimiter
from app.db.models.models import Account, Employee
from app.services.employees import role_of

login_attempts = RateLimiter(limit=10, window_seconds=300)


def _session(db: Session, employee: Employee, account: Account) -> dict:
    return {
        "access_token": security.create_token(account.account_id, account.token_version),
        "token_type": "bearer",
        "user": {
            "name": employee.name,
            "email": employee.email,
            "role": role_of(db, employee.ssn),
            "must_change_password": account.must_change_password,
        },
    }


def login(db: Session, email: str, password: str) -> dict:
    login_attempts.check(email.strip().lower())
    found = (
        db.query(Employee, Account)
        .join(Account, Account.employee_ssn == Employee.ssn)
        .filter(func.lower(Employee.email) == email.strip().lower())
        .first()
    )
    if not found:
        security.verify_password(password, security.DUMMY_HASH)
        raise HTTPException(401, "Incorrect email or password")
    employee, account = found
    if not security.verify_password(password, account.password_hash) or not employee.is_active:
        raise HTTPException(401, "Incorrect email or password")
    return _session(db, employee, account)


def change_password(db: Session, employee: Employee, current: str, new: str) -> dict:
    account = db.query(Account).filter(Account.employee_ssn == employee.ssn).one()
    if not security.verify_password(current, account.password_hash):
        raise HTTPException(400, "Current password is incorrect")
    if current == new:
        raise HTTPException(400, "Choose a different password")
    account.password_hash = security.hash_password(new)
    account.must_change_password = False
    account.token_version += 1
    db.commit()
    return _session(db, employee, account)
