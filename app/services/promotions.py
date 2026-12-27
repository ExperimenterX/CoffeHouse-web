"""Promotion rules.

A promotion applies to a menu item when it is active, lists that item, and the
shop's current day and time fall inside its window (no day means every day, no
times means all day). Promotions never stack: the largest discount wins.
"""
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.db.models.models import MenuItem, PromotedMenuItem, Promotion
from app.services.common import get_or_404


def is_eligible(promo: Promotion, at: datetime) -> bool:
    if not promo.is_active:
        return False
    if promo.day and promo.day != at.strftime("%A"):
        return False
    if promo.start_time and at.time() < promo.start_time:
        return False
    if promo.end_time and at.time() >= promo.end_time:
        return False
    return True


def best_by_item(db: Session, at: datetime) -> dict[str, Promotion]:
    best: dict[str, Promotion] = {}
    for promo in db.query(Promotion).filter(Promotion.is_active).order_by(Promotion.promo_id):
        if not is_eligible(promo, at):
            continue
        for link in promo.items:
            if link.name not in best or promo.discount > best[link.name].discount:
                best[link.name] = promo
    return best


def line_discount(unit_price: Decimal, quantity: int, promo: Promotion | None) -> Decimal:
    if promo is None:
        return Decimal("0.00")
    return (unit_price * quantity * promo.discount / 100).quantize(Decimal("0.01"), ROUND_HALF_UP)


def _out(promo: Promotion) -> dict:
    return {
        "promo_id": promo.promo_id,
        "description": promo.description,
        "discount": float(promo.discount),
        "day": promo.day,
        "start_time": promo.start_time,
        "end_time": promo.end_time,
        "is_active": promo.is_active,
        "items": sorted(link.name for link in promo.items),
    }


def list_promotions(db: Session) -> list[dict]:
    return [_out(p) for p in db.query(Promotion).order_by(Promotion.promo_id)]


def create_promotion(db: Session, data: dict) -> dict:
    names = set(data.pop("items"))
    known = {n for (n,) in db.query(MenuItem.name).filter(MenuItem.name.in_(names))}
    if names - known:
        raise HTTPException(400, f"Unknown menu items: {', '.join(sorted(names - known))}")
    data["discount"] = Decimal(str(data["discount"])).quantize(Decimal("0.01"))
    promo = Promotion(**data, is_active=True, items=[PromotedMenuItem(name=n) for n in names])
    db.add(promo)
    db.commit()
    return _out(promo)


def set_active(db: Session, promo_id: int, is_active: bool) -> dict:
    promo = get_or_404(db, Promotion, promo_id, "Promotion")
    promo.is_active = is_active
    db.commit()
    return _out(promo)
