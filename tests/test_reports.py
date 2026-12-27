import psycopg2
from conftest import URL, balance, pay, place, run_sql

from app.services.common import shop_now


def month_row():
    keys = ["revenue", "discounts", "cogs", "gross_profit", "restock_spend",
            "orders_count", "items_sold", "lines_missing_cost"]
    return dict(zip(keys, map(float, run_sql("SELECT * FROM report_current_month()")[0])))


def clear_history():
    run_sql("TRUNCATE order_update, refil_update, transactions, restocks, restock_request, refill, "
            "customer_orders, orders RESTART IDENTITY CASCADE")
    run_sql("UPDATE promotion SET is_active = FALSE")
    # Opening cash, dated outside the month under test.
    run_sql("INSERT INTO transactions (type, amount, balance, timestamp) VALUES ('order', 0, 100, '2000-01-01')")


def test_current_month_revenue_cost_and_profit(client, manager, barista):
    clear_history()
    client.post("/promotions", headers=manager, json={"description": "Half", "discount": 50, "items": ["Mocha"]})
    client.post("/refill", headers=manager, json={"item_name": "milk", "quantity": 200})  # 10.00
    kept = place(client, ("Mocha", 2), ("Latte", 1))        # 5.00 + 4.50, discount 5.00
    pay(client, kept)
    refunded = place(client, ("Espresso", 1))              # refunded and restocked
    pay(client, refunded)
    client.post(f"/orders/track/{refunded['tracking_token']}/cancel")
    wasted = place(client, ("Espresso", 1))                # refunded after preparation began
    pay(client, wasted)
    client.patch(f"/orders/{wasted['order_id']}/status", headers=barista, json={"status": "preparing"})
    client.patch(f"/orders/{wasted['order_id']}/status", headers=barista, json={"status": "cancelled"})
    place(client, ("Latte", 5))                            # never paid

    mocha_cost = 15 * 0.10 + 30 * 0.15 + 150 * 0.05   # 13.50 per cup
    latte_cost = 15 * 0.10 + 200 * 0.05               # 11.50
    cogs = 2 * mocha_cost + latte_cost + 2.0          # plus the wasted espresso
    assert month_row() == {
        "revenue": 9.5, "discounts": 5.0, "cogs": cogs, "gross_profit": round(9.5 - cogs, 2),
        "restock_spend": 10.0, "orders_count": 1.0, "items_sold": 3.0, "lines_missing_cost": 0.0,
    }

    data = client.get("/reports/dashboard", headers=manager).json()
    assert data["summary"]["revenue"] == 9.5
    assert data["items"][0]["item_name"] == "Mocha" and data["items"][0]["net_sales"] == 5.0
    assert data["discounts"][0]["total_discount"] == 5.0


def test_report_endpoints(client, manager):
    pay(client, place(client, ("Latte", 1)))
    client.post("/refill", headers=manager, json={"item_name": "milk", "quantity": 100})
    today = shop_now().date()
    query = f"?start_date={today}&end_date={today}"
    for kind in ("sales", "refill", "balance"):
        for style in ("simple", "verbose"):
            response = client.get(f"/reports/{style}/{kind}{query}", headers=manager)
            assert response.status_code == 200, f"{style}/{kind}: {response.text}"
            if style == "verbose":
                assert response.json()["report"], kind
    entries = client.get(f"/reports/verbose/balance{query}", headers=manager).json()["report"]
    assert entries[0]["balance"] == balance()
    backwards = client.get(f"/reports/simple/sales?start_date={today}&end_date=2000-01-01", headers=manager)
    assert backwards.status_code == 400


def test_upgrading_the_original_database_preserves_data():
    """schema.sql with its sample rows stands in for a database created by the old app."""
    from migrate import BASELINE, migrate

    run_sql("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
    conn = psycopg2.connect(URL)
    conn.set_client_encoding("UTF8")
    with conn, conn.cursor() as cur:
        cur.execute(BASELINE.read_text(encoding="utf-8"))
    conn.close()
    before = run_sql("SELECT count(*), sum(total_amt) FROM orders")

    assert len(migrate(URL)) == 3
    assert migrate(URL) == []  # re-running is a no-op
    assert run_sql("SELECT count(*), sum(total_amt) FROM orders") == before
    assert run_sql("SELECT DISTINCT status FROM orders") == [("completed",)]
    assert run_sql("SELECT count(*) FROM shift_schedule")[0][0] == 5
    assert run_sql("SELECT count(*) FROM customer_orders WHERE unit_cost IS NOT NULL")[0][0] == 0
    assert run_sql("SELECT stock_quantity FROM inventory WHERE name = 'donut_piece'")[0][0] == 0
    # Unknown history is reported as unknown, never as zero.
    assert month_row()["lines_missing_cost"] == 6
    assert run_sql("SELECT DISTINCT net_sales, cogs FROM report_item_sales(CURRENT_DATE, CURRENT_DATE)") == [(None, None)]


def test_init_refuses_a_non_empty_schema():
    import pytest
    from migrate import migrate

    run_sql("DROP SCHEMA public CASCADE; CREATE SCHEMA public; CREATE TABLE precious (x int);")
    with pytest.raises(SystemExit):
        migrate(URL, init=True)
    assert run_sql("SELECT to_regclass('precious') IS NOT NULL")[0][0]
