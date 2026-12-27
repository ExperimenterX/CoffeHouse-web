"""HTTP routes. Access level is declared on every non-public route."""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import barista_only, manager_only, signed_in, staff
from app.core.ratelimit import RateLimiter
from app.db.dbclient import get_db
from app.db.models.models import Employee
from app.db.schemas import schemas as s
from app.services import (
    assistant, auth, employees, inventory, menu, orders, promotions, reports, schedules,
)
from app.services.common import shop_now

router = APIRouter()
order_limit = RateLimiter(limit=20, window_seconds=60)
ask_limit = RateLimiter(limit=10, window_seconds=60)


@router.get("/test")
def test():
    return {"message": "API is working"}


# --- Public: menu, ordering, assistant ---------------------------------------

@router.get("/menuitems")
def menu_items(gluten_free: bool = False, db: Session = Depends(get_db)):
    return menu.list_menu(db, gluten_free)


@router.get("/on-shift")
def on_shift(db: Session = Depends(get_db)):
    return schedules.on_shift(db)


@router.post("/orders", status_code=201, dependencies=[Depends(order_limit)])
def create_order(body: s.OrderIn, db: Session = Depends(get_db)):
    data = body.model_dump()
    return orders.create_order(db, data["order_info"], data["customer"])


@router.get("/orders/track/{token}")
def track_order(token: str, db: Session = Depends(get_db)):
    return orders.track(db, token)


@router.post("/orders/track/{token}/pay", dependencies=[Depends(order_limit)])
def pay_order(token: str, body: s.PaymentIn, db: Session = Depends(get_db)):
    return orders.pay(db, token, body.payment_method)


@router.post("/orders/track/{token}/cancel", dependencies=[Depends(order_limit)])
def cancel_order(token: str, db: Session = Depends(get_db)):
    return orders.cancel_by_customer(db, token)


@router.post("/assistant/ask", dependencies=[Depends(ask_limit)])
def ask(body: s.QuestionIn, db: Session = Depends(get_db), complete=Depends(assistant.get_completion)):
    return assistant.ask(db, body.question, complete)


# --- Authentication ------------------------------------------------------------

@router.post("/auth/login")
def login(body: s.LoginIn, db: Session = Depends(get_db)):
    return auth.login(db, body.email, body.password)


@router.get("/auth/me")
def me(who=Depends(signed_in), db: Session = Depends(get_db)):
    employee, account = who
    return {
        "name": employee.name,
        "email": employee.email,
        "role": employees.role_of(db, employee.ssn),
        "must_change_password": account.must_change_password,
    }


@router.post("/auth/change-password")
def change_password(body: s.PasswordChangeIn, who=Depends(signed_in), db: Session = Depends(get_db)):
    return auth.change_password(db, who[0], body.current_password, body.new_password)


# --- Staff: barista and manager ------------------------------------------------

@router.get("/orders/queue")
def order_queue(user: Employee = Depends(staff), db: Session = Depends(get_db)):
    return orders.queue(db)


@router.patch("/orders/{order_id}/status")
def order_status(order_id: int, body: s.StatusIn, user: Employee = Depends(staff), db: Session = Depends(get_db)):
    return orders.set_status(db, user, order_id, body.status)


def _visible_inventory(db: Session, user: Employee):
    return inventory.list_inventory(db, include_cost=employees.role_of(db, user.ssn) == "manager")


@router.get("/inventory")
def list_inventory(user: Employee = Depends(staff), db: Session = Depends(get_db)):
    return _visible_inventory(db, user)


@router.get("/inventory/{name}")
def inventory_item(name: str, user: Employee = Depends(staff), db: Session = Depends(get_db)):
    for item in _visible_inventory(db, user):
        if item["name"] == name:
            return item
    raise HTTPException(404, "Item not found")


@router.post("/restock-requests", status_code=201)
def request_restock(body: s.RestockRequestIn, user: Employee = Depends(staff), db: Session = Depends(get_db)):
    return inventory.create_request(db, user, body.item_name, body.quantity, body.note)


@router.get("/restock-requests")
def restock_requests(user: Employee = Depends(staff), db: Session = Depends(get_db)):
    own = None if employees.role_of(db, user.ssn) == "manager" else user.ssn
    return inventory.list_requests(db, own)


@router.get("/me/schedule")
def my_schedule(user: Employee = Depends(barista_only), db: Session = Depends(get_db)):
    start = shop_now().date().replace(day=1)
    end = (start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
    hours = schedules.assigned_hours(db, start, end, user.ssn)
    return {
        "shifts": schedules.current_shifts(db, user.ssn).get(user.ssn, []),
        "start_date": start,
        "end_date": end,
        "assigned_hours": hours[0]["hours"] if hours else 0,
    }


# --- Manager: employees and schedules ------------------------------------------

@router.get("/baristas")
def list_baristas(user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return employees.list_baristas(db)


@router.get("/managers")
def list_managers(user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return employees.list_managers(db)


@router.post("/employees", status_code=201)
def enroll(body: s.EmployeeIn, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return employees.enroll(db, user, body.model_dump())


@router.patch("/employees/{ssn}")
def update_employee(ssn: str, body: s.EmployeeUpdate, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return employees.update(db, ssn, body.model_dump(exclude_unset=True))


@router.delete("/employees/{ssn}")
def deactivate(ssn: str, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return employees.deactivate(db, user, ssn)


@router.post("/employees/{ssn}/credentials")
def reset_credentials(ssn: str, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return employees.reset_credentials(db, user, ssn)


@router.put("/employees/{ssn}/schedule")
def update_schedule(ssn: str, body: s.ShiftDays, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return schedules.update_schedule(db, ssn, body.days_working, body.start_time, body.end_time)


@router.get("/schedules/hours")
def assigned_hours(start_date: date, end_date: date, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return schedules.assigned_hours(db, start_date, end_date)


# --- Manager: inventory, promotions, menu --------------------------------------

@router.post("/refill")
def refill(body: s.RefillIn, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return inventory.refill_now(db, user, body.item_name, body.quantity)


@router.patch("/restock-requests/{request_id}")
def review_restock(request_id: int, body: s.RestockReviewIn, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return inventory.review_request(db, user, request_id, body.action)


@router.get("/promotions")
def list_promotions(user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return promotions.list_promotions(db)


@router.post("/promotions", status_code=201)
def create_promotion(body: s.PromotionIn, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return promotions.create_promotion(db, body.model_dump())


@router.patch("/promotions/{promo_id}")
def toggle_promotion(promo_id: int, body: s.PromotionToggle, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return promotions.set_active(db, promo_id, body.is_active)


@router.patch("/menuitems/{name}/dietary")
def set_dietary(name: str, body: s.DietaryIn, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return menu.set_dietary(db, name, body.model_dump())


# --- Manager: reports ----------------------------------------------------------

@router.get("/reports/dashboard")
def dashboard(user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return reports.dashboard(db)


@router.get("/reports/simple/sales")
def simple_sales(start_date: date, end_date: date, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return reports.summary(db, start_date, end_date)


@router.get("/reports/simple/refill")
def simple_refill(start_date: date, end_date: date, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    found = reports.refills(db, start_date, end_date)
    return {"total_expense": round(sum(r["total_amt"] for r in found), 2), "refill_count": len(found)}


@router.get("/reports/simple/balance")
def simple_balance(start_date: date, end_date: date, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    entries = reports.balance(db, start_date, end_date)
    return {"closing_balance": entries[0]["balance"] if entries else None, "entries": len(entries)}


@router.get("/reports/verbose/sales")
def verbose_sales(start_date: date, end_date: date, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return {"report": reports.sales(db, start_date, end_date)}


@router.get("/reports/verbose/refill")
def verbose_refill(start_date: date, end_date: date, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return {"report": reports.refills(db, start_date, end_date)}


@router.get("/reports/verbose/balance")
def verbose_balance(start_date: date, end_date: date, user: Employee = Depends(manager_only), db: Session = Depends(get_db)):
    return {"report": reports.balance(db, start_date, end_date)}
