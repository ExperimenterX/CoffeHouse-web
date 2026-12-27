"""Create or reset a manager login from the server's shell (bootstraps the first account).

    python -m app.cli manager --email alice@coffee.com
    python -m app.cli manager --email you@shop.com --ssn 000-00-0000 --name "Your Name"

The password is prompted for, never passed on the command line.
"""
import argparse
import getpass
import sys

from sqlalchemy import func

from app.core import security
from app.db.dbclient import SessionLocal
from app.db.models.models import Account, Employee, Manager


def create_manager(db, email: str, password: str, ssn: str | None = None, name: str | None = None) -> None:
    if not 10 <= len(password.encode()) <= 72:
        raise ValueError("Password must be 10 to 72 characters")
    employee = db.query(Employee).filter(func.lower(Employee.email) == email.lower()).first()
    if employee is None:
        if not (ssn and name):
            raise ValueError("No employee has that email. Pass --ssn and --name to create one.")
        employee = Employee(ssn=ssn, name=name, email=email, is_active=True)
        db.add(employee)
        db.flush()
        db.add(Manager(ssn=ssn, ownership=0))
    elif not db.get(Manager, employee.ssn):
        raise ValueError("That employee is not a manager")
    employee.is_active = True

    account = db.query(Account).filter(Account.employee_ssn == employee.ssn).first()
    if account is None:
        account = Account(employee_ssn=employee.ssn, token_version=1)
        db.add(account)
    else:
        account.token_version += 1
    account.password_hash = security.hash_password(password)
    account.must_change_password = False
    db.commit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["manager"])
    parser.add_argument("--email", required=True)
    parser.add_argument("--ssn")
    parser.add_argument("--name")
    args = parser.parse_args()
    password = getpass.getpass("New password: ")
    if password != getpass.getpass("Repeat password: "):
        sys.exit("Passwords do not match")
    with SessionLocal() as session:
        try:
            create_manager(session, args.email, password, args.ssn, args.name)
        except ValueError as error:
            sys.exit(str(error))
    print("Manager login ready.")
