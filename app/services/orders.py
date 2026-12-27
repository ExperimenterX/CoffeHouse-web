"""Order lifecycle.

pending_payment -> paid -> preparing -> completed
       |            |          |
       +------------+----------+--> cancelled

Creating an order fixes prices and discounts but reserves nothing. Payment
(simulated) deducts ingredients and writes the ledger entry in one database
transaction. Cancelling a paid order refunds it; ingredients go back into stock
only if preparation had not started.
"""
import secrets
from datetime import timedelta
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models.models import Barista, Customer, Employee, MenuItem, Order, OrderLine
from app.services import inventory, ledger, menu, promotions
from app.services.common import get_or_404, shop_now

PAYMENT_WINDOW = timedelta(minutes=30)
STAFF_TRANSITIONS = {
    "preparing": {"paid"},
    "completed": {"preparing"},
    "cancelled": {"pending_payment", "paid", "preparing"},
}


def serialize(order: Order, *, staff: bool = False) -> dict:
    data = {
        "order_id": order.order_id,
        "status": order.status,
        "created_at": order.timestamp,
        "paid_at": order.paid_at,
        "payment_method": order.payment_method,
        "total_amt": float(order.total_amt),
        "discount_total": float(sum((l.discount_amt for l in order.lines), Decimal(0))),
        "items": [
            {
                "item_name": l.menu_item,
                "quantity": l.item_quant,
                "unit_price": None if l.unit_price is None else float(l.unit_price),
                "discount": float(l.discount_amt),
            }
            for l in order.lines
        ],
    }
    if staff:
        data["customer_name"] = order.customer.name if order.customer else None
    return data


def _find_customer(db: Session, name: str, email: str | None) -> Customer:
    if email:
        # A public request never renames or reveals an existing customer record.
        existing = db.query(Customer).filter(func.lower(Customer.email) == email.lower()).first()
        if existing:
            return existing
    customer = Customer(name=name.strip(), email=email)
    db.add(customer)
    db.flush()
    return customer


def create_order(db: Session, items: list[dict], customer: dict) -> dict:
    wanted: dict[str, int] = {}
    for item in items:
        wanted[item["item_name"]] = wanted.get(item["item_name"], 0) + item["quantity"]

    products = {m.name: m for m in db.query(MenuItem).filter(MenuItem.name.in_(wanted))}
    missing = sorted(set(wanted) - set(products))
    if missing:
        raise HTTPException(400, f"Not on the menu: {', '.join(missing)}")

    deals = promotions.best_by_item(db, shop_now())
    lines, total = [], Decimal(0)
    for name, quantity in wanted.items():
        price = products[name].price.quantize(Decimal("0.01"))
        promo = deals.get(name)
        discount = promotions.line_discount(price, quantity, promo)
        total += price * quantity - discount
        lines.append(OrderLine(
            menu_item=name, item_quant=quantity, unit_price=price,
            discount_amt=discount, promo_id=promo.promo_id if promo else None,
        ))

    order = Order(
        customer=_find_customer(db, customer["name"], customer.get("email")),
        total_amt=total, access_token=secrets.token_urlsafe(24),
        status="pending_payment", lines=lines,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return {**serialize(order), "tracking_token": order.access_token}


def _by_token(db: Session, token: str, lock: bool = False) -> Order:
    query = db.query(Order).filter(Order.access_token == token)
    if lock:
        query = query.with_for_update(of=Order).populate_existing()
    order = query.first()
    if order is None:
        raise HTTPException(404, "Order not found")
    return order


def track(db: Session, token: str) -> dict:
    return serialize(_by_token(db, token))


def _requirements(db: Session, order: Order):
    recipes = menu.recipes_by_item(db)
    needed: dict[str, Decimal] = {}
    for line in order.lines:
        ingredients = recipes.get(line.menu_item)
        if not ingredients:
            raise HTTPException(409, f"{line.menu_item} has no recipe and cannot be sold")
        for name, per_unit, _ in ingredients:
            needed[name] = needed.get(name, Decimal(0)) + per_unit * line.item_quant
    return recipes, needed


def pay(db: Session, token: str, payment_method: str) -> dict:
    order = _by_token(db, token, lock=True)
    if order.status != "pending_payment":
        raise HTTPException(409, f"Order is already {order.status}")
    if shop_now() - order.timestamp > PAYMENT_WINDOW:
        raise HTTPException(409, "This order has expired. Please order again.")

    recipes, needed = _requirements(db, order)
    stock = inventory.lock_items(db, needed)
    short = sorted(n for n, qty in needed.items() if stock[n].stock_quantity < qty)
    if short:
        raise HTTPException(409, f"Not enough stock: {', '.join(short)}")
    for name, qty in needed.items():
        stock[name].stock_quantity -= qty
    for line in order.lines:
        line.unit_cost = sum(
            (per_unit * stock[name].price for name, per_unit, _ in recipes[line.menu_item]), Decimal(0)
        )

    order.status = "paid"
    order.payment_method = payment_method
    order.paid_at = shop_now()
    ledger.record(db, "order", order.total_amt, order_id=order.order_id)
    db.commit()
    return serialize(order)


def _cancel(db: Session, order: Order) -> None:
    if order.status == "paid":
        # Nothing has been made yet, so the ingredients go back.
        _, needed = _requirements(db, order)
        stock = inventory.lock_items(db, needed)
        for name, qty in needed.items():
            stock[name].stock_quantity += qty
        order.stock_returned = True
    if order.status != "pending_payment":
        ledger.record(db, "refund", -order.total_amt, order_id=order.order_id)
    order.status = "cancelled"


def cancel_by_customer(db: Session, token: str) -> dict:
    order = _by_token(db, token, lock=True)
    if order.status not in ("pending_payment", "paid"):
        raise HTTPException(409, f"An order that is {order.status} can no longer be cancelled here")
    _cancel(db, order)
    db.commit()
    return serialize(order)


def queue(db: Session) -> list[dict]:
    active = (
        db.query(Order).filter(Order.status.in_(["paid", "preparing"]))
        .order_by(Order.paid_at, Order.order_id).all()
    )
    return [serialize(o, staff=True) for o in active]


def set_status(db: Session, employee: Employee, order_id: int, status: str) -> dict:
    order = get_or_404(db, Order, order_id, "Order", lock=True)
    if order.status not in STAFF_TRANSITIONS[status]:
        raise HTTPException(409, f"Cannot move an order from {order.status} to {status}")
    if status == "cancelled":
        _cancel(db, order)
    else:
        order.status = status
        if status == "preparing" and db.get(Barista, employee.ssn):
            order.prepared_by = employee.ssn
        if status == "completed":
            order.completed_at = shop_now()
    db.commit()
    return serialize(order, staff=True)
