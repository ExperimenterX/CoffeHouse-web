from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.db.models.models import Employee, Inventory, Refill, Restock, RestockRequest
from app.services import ledger
from app.services.common import get_or_404, shop_now

CENT = Decimal("0.01")


def lock_items(db: Session, names) -> dict[str, Inventory]:
    """Row-lock inventory in name order, so concurrent orders cannot deadlock or oversell."""
    found = (
        db.query(Inventory)
        .filter(Inventory.name.in_(list(names)))
        .order_by(Inventory.name)
        .with_for_update()
        .populate_existing()
        .all()
    )
    return {item.name: item for item in found}


def list_inventory(db: Session, include_cost: bool) -> list[dict]:
    result = []
    for item in db.query(Inventory).order_by(Inventory.name):
        row = {"name": item.name, "unit": item.unit, "stock_quantity": float(item.stock_quantity)}
        if include_cost:
            row["price"] = float(item.price)
        result.append(row)
    return result


def _refill(db: Session, manager_ssn: str, item_name: str, quantity: Decimal) -> Refill:
    item = lock_items(db, [item_name]).get(item_name)
    if item is None:
        raise HTTPException(404, f"{item_name} not found in inventory")
    cost = (item.price * quantity).quantize(CENT)
    refill = Refill(total_amt=cost, placed_by=manager_ssn)
    db.add(refill)
    db.flush()
    db.add(Restock(inventory_name=item.name, refill_id=refill.refill_id, refill_quant=quantity))
    item.stock_quantity += quantity
    ledger.record(db, "refill", -cost, refill_id=refill.refill_id)
    return refill


def refill_now(db: Session, manager: Employee, item_name: str, quantity: float) -> dict:
    refill = _refill(db, manager.ssn, item_name, Decimal(str(quantity)).quantize(CENT))
    db.commit()
    return {"refill_id": refill.refill_id, "total_amt": float(refill.total_amt)}


def _request_out(req: RestockRequest, names: dict) -> dict:
    return {
        "request_id": req.request_id,
        "item_name": req.inventory_name,
        "quantity": float(req.quantity),
        "note": req.note,
        "status": req.status,
        "requested_by": names.get(req.requested_by),
        "requested_at": req.requested_at,
        "reviewed_by": names.get(req.reviewed_by),
    }


def _names(db: Session) -> dict:
    return dict(db.query(Employee.ssn, Employee.name).all())


def create_request(db: Session, employee: Employee, item_name: str, quantity: float, note) -> dict:
    get_or_404(db, Inventory, item_name, "Inventory item")
    req = RestockRequest(
        inventory_name=item_name, quantity=Decimal(str(quantity)).quantize(CENT),
        note=note, requested_by=employee.ssn,
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return _request_out(req, _names(db))


def list_requests(db: Session, only_for: str | None) -> list[dict]:
    query = db.query(RestockRequest)
    if only_for:
        query = query.filter(RestockRequest.requested_by == only_for)
    names = _names(db)
    return [_request_out(r, names) for r in query.order_by(RestockRequest.request_id.desc()).limit(100)]


TRANSITIONS = {
    "approve": ({"pending"}, "approved"),
    "reject": ({"pending", "approved"}, "rejected"),
    "fulfill": ({"approved"}, "fulfilled"),
}


def review_request(db: Session, manager: Employee, request_id: int, action: str) -> dict:
    req = get_or_404(db, RestockRequest, request_id, "Restock request", lock=True)
    allowed, new_status = TRANSITIONS[action]
    if req.status not in allowed:
        raise HTTPException(409, f"Cannot {action} a request that is {req.status}")
    if action == "fulfill":
        req.refill_id = _refill(db, manager.ssn, req.inventory_name, req.quantity).refill_id
    req.status = new_status
    req.reviewed_by = manager.ssn
    req.reviewed_at = shop_now()
    db.commit()
    return _request_out(req, _names(db))
