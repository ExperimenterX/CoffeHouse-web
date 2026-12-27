"""Promotions, restocking and schedules."""
from datetime import datetime, time, timedelta

import pytest
from conftest import BOB, balance, pay, place, run_sql, stock

from app.db.models.models import Promotion
from app.services import promotions
from app.services.common import shop_now

MONDAY_9AM = datetime(2026, 1, 5, 9, 0)


@pytest.mark.parametrize("changes, at, expected", [
    ({}, MONDAY_9AM, True),
    ({"is_active": False}, MONDAY_9AM, False),
    ({}, MONDAY_9AM + timedelta(days=1), False),
    ({}, MONDAY_9AM.replace(hour=8, minute=0), True),
    ({}, MONDAY_9AM.replace(hour=10, minute=0), False),  # end is exclusive
    ({"day": None, "start_time": None, "end_time": None}, MONDAY_9AM + timedelta(days=3, hours=10), True),
])
def test_promotion_eligibility(changes, at, expected):
    promo = Promotion(**{"is_active": True, "day": "Monday", "start_time": time(8), "end_time": time(10), **changes})
    assert promotions.is_eligible(promo, at) is expected


def test_best_single_discount_is_applied_and_recorded(client, manager):
    # Replace the sample promotions so the result does not depend on today's date.
    run_sql("UPDATE promotion SET is_active = FALSE")
    for percent in (10, 25):
        response = client.post("/promotions", headers=manager, json={
            "description": f"{percent}% off", "discount": percent, "items": ["Latte"]})
        assert response.status_code == 201, response.text
    best = response.json()["promo_id"]

    latte = next(m for m in client.get("/menuitems").json() if m["name"] == "Latte")
    assert latte["promotion"] == "25% off" and latte["discounted_price"] == 3.37

    order = place(client, ("Latte", 2), ("Espresso", 1))
    assert order["discount_total"] == 2.25 and order["total_amt"] == 9.75
    client.patch(f"/promotions/{best}", headers=manager, json={"is_active": False})
    money = balance()
    assert pay(client, order).status_code == 200  # price agreed at order time holds
    assert balance() == money + 9.75
    stored = run_sql("SELECT promo_id, discount_amt FROM customer_orders WHERE order_id = %s AND menu_item = 'Latte'",
                     (order["order_id"],))[0]
    assert stored[0] == best and float(stored[1]) == 2.25


def test_promotion_validation(client, manager):
    base = {"description": "x", "discount": 10, "items": ["Latte"]}
    for bad in ({"discount": 100}, {"start_time": "09:00"}, {"start_time": "10:00", "end_time": "09:00"},
                {"items": []}, {"day": "Funday"}):
        assert client.post("/promotions", headers=manager, json={**base, **bad}).status_code == 422, bad
    assert client.post("/promotions", headers=manager, json={**base, "items": ["Gold"]}).status_code == 400


def test_restock_request_approval_and_fulfilment(client, manager, barista):
    milk, money = stock("milk"), balance()
    created = client.post("/restock-requests", headers=barista, json={"item_name": "milk", "quantity": 1000})
    assert created.status_code == 201, created.text
    path = f"/restock-requests/{created.json()['request_id']}"
    assert client.patch(path, headers=manager, json={"action": "fulfill"}).status_code == 409
    assert client.patch(path, headers=manager, json={"action": "approve"}).json()["status"] == "approved"
    assert stock("milk") == milk
    assert client.patch(path, headers=manager, json={"action": "fulfill"}).json()["status"] == "fulfilled"
    assert stock("milk") == milk + 1000
    assert balance() == money - 50
    assert client.patch(path, headers=manager, json={"action": "fulfill"}).status_code == 409
    assert client.get("/restock-requests", headers=barista).json()[0]["reviewed_by"] == "Alice Manager"


def test_direct_refill_and_insufficient_funds(client, manager):
    milk, money = stock("milk"), balance()
    assert client.post("/refill", headers=manager, json={"item_name": "milk", "quantity": 100}).status_code == 200
    assert (stock("milk"), balance()) == (milk + 100, money - 5)
    broke = client.post("/refill", headers=manager, json={"item_name": "milk", "quantity": 1_000_000})
    assert broke.status_code == 409
    assert (stock("milk"), balance()) == (milk + 100, money - 5)
    assert client.post("/refill", headers=manager, json={"item_name": "gold", "quantity": 1}).status_code == 404


def test_schedule_changes_and_assigned_hours(client, manager, barista):
    today = shop_now().date()
    every_day = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    # Pretend a 2-hour daily schedule has been running for the past 7 days.
    run_sql("DELETE FROM shift_schedule WHERE barista_ssn = %s", (BOB,))
    for day in every_day:
        run_sql("INSERT INTO shift_schedule (barista_ssn, day_of_week, start_time, end_time, effective_from) "
                "VALUES (%s, %s, '09:00', '11:00', %s)", (BOB, day, today - timedelta(days=7)))

    updated = client.put(f"/employees/{BOB}/schedule", headers=manager,
                         json={"days_working": every_day, "start_time": "09:00", "end_time": "14:00"})
    assert updated.status_code == 200, updated.text
    query = f"/schedules/hours?start_date={today - timedelta(days=7)}&end_date={today + timedelta(days=6)}"
    bob = next(r for r in client.get(query, headers=manager).json() if r["ssn"] == BOB)
    assert bob["shifts"] == 14 and bob["hours"] == 7 * 2 + 7 * 5  # history is preserved

    mine = client.get("/me/schedule", headers=barista).json()
    assert len(mine["shifts"]) == 7 and mine["assigned_hours"] > 0
    invalid = client.put(f"/employees/{BOB}/schedule", headers=manager,
                         json={"days_working": ["Monday"], "start_time": "14:00", "end_time": "09:00"})
    assert invalid.status_code == 422
