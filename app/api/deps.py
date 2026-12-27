import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core import security
from app.db.dbclient import get_db
from app.db.models.models import Account, Employee
from app.services.employees import role_of

bearer = HTTPBearer(auto_error=False)


def signed_in(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)
) -> tuple[Employee, Account]:
    """Valid token for an active employee, checked against the database on every request."""
    unauthorised = HTTPException(401, "Please sign in", headers={"WWW-Authenticate": "Bearer"})
    if credentials is None:
        raise unauthorised
    try:
        claims = security.decode_token(credentials.credentials)
        account = db.get(Account, int(claims["sub"]))
    except (jwt.InvalidTokenError, ValueError):
        raise unauthorised
    if account is None or account.token_version != claims["ver"]:
        raise unauthorised
    employee = db.get(Employee, account.employee_ssn)
    if not employee.is_active:
        raise unauthorised
    return employee, account


def require(*roles: str):
    def dependency(who=Depends(signed_in), db: Session = Depends(get_db)) -> Employee:
        employee, account = who
        if account.must_change_password:
            raise HTTPException(403, "Change your temporary password first")
        if role_of(db, employee.ssn) not in roles:
            raise HTTPException(403, "You do not have permission to do that")
        return employee

    return dependency


staff = require("barista", "manager")
manager_only = require("manager")
barista_only = require("barista")
