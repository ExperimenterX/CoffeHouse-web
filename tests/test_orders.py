from concurrent.futures import ThreadPoolExecutor

from conftest import BOB, balance, pay, place, run_sql, stock


def test_full_lifecycle_keeps_order_ledger_and_inventory_consistent(client, barista):
    beans, milk, money = stock("coffee_beans"), stock("milk"), balance()
    order = place(client, ("Latte", 2), ("Espresso", 1))
    assert order["status"] == "pending_payment"
    assert stock("coffee_beans") == beans  # nothing reserved until payment

    paid = pay(client, order, "credit_card")
    assert paid.status_code == 200, paid.text
    assert paid.json()["status"] == "paid"
    assert stock("coffee_beans") == beans - (2 * 15 + 20)
    assert stock("milk") == milk - 400
    assert balance() == money + order["total_amt"]
    assert pay(client, order).status_code == 409  # never charged twice

    queue = client.get("/orders/queue", headers=barista).json()
    assert [o["order_id"] for o in queue] == [order["order_id"]]
    assert queue[0]["customer_name"] == "Sam"

    path = f"/orders/{order['order_id']}/status"
    assert client.patch(path, headers=barista, json={"status": "completed"}).status_code == 409
    assert client.patch(path, headers=barista, json={"status": "preparing"}).status_code == 200
    assert run_sql("SELECT prepared_by FROM orders WHERE order_id = %s", (order["order_id"],))[0][0] == BOB
    assert client.patch(path, headers=barista, json={"status": "completed"}).status_code == 200
    assert client.get(f"/orders/track/{order['tracking_token']}").json()["status"] == "completed"
    assert client.get("/orders/queue", headers=barista).json() == []

    # Ingredient cost is captured: latte 15*0.10 + 200*0.05, espresso 20*0.10
    costs = dict(run_sql("SELECT menu_item, unit_cost FROM customer_orders WHERE order_id = %s", (order["order_id"],)))
    assert float(costs["Latte"]) == 11.5 and float(costs["Espresso"]) == 2.0


def test_every_menu_item_and_payment_method_works(client):
    names = [m["name"] for m in client.get("/menuitems").json()]
    assert {"Crossiant", "donut"} <= set(names)
    for method in ("cash", "credit_card", "debit_card"):
        response = pay(client, place(client, *[(n, 1) for n in names]), method)
        assert response.status_code == 200, response.text
        assert response.json()["payment_method"] == method


def test_cancelling_before_preparation_refunds_and_restocks(client):
    beans, money = stock("coffee_beans"), balance()
    order = place(client, ("Espresso", 3))
    pay(client, order)
    assert client.post(f"/orders/track/{order['tracking_token']}/cancel").json()["status"] == "cancelled"
    assert stock("coffee_beans") == beans
    assert balance() == money
    assert client.post(f"/orders/track/{order['tracking_token']}/cancel").status_code == 409


def test_cancelling_during_preparation_refunds_without_restocking(client, barista):
    beans, money = stock("coffee_beans"), balance()
    order = place(client, ("Espresso", 1))
    pay(client, order)
    path = f"/orders/{order['order_id']}/status"
    client.patch(path, headers=barista, json={"status": "preparing"})
    assert client.post(f"/orders/track/{order['tracking_token']}/cancel").status_code == 409
    assert client.patch(path, headers=barista, json={"status": "cancelled"}).status_code == 200
    assert stock("coffee_beans") == beans - 20
    assert balance() == money


def test_insufficient_stock_changes_nothing(client):
    run_sql("UPDATE inventory SET stock_quantity = 100 WHERE name = 'milk'")
    beans, money = stock("coffee_beans"), balance()
    response = pay(client, place(client, ("Espresso", 1), ("Latte", 1)))
    assert response.status_code == 409 and "milk" in response.json()["detail"]
    assert (stock("coffee_beans"), stock("milk"), balance()) == (beans, 100, money)


def test_concurrent_payments_cannot_oversell(client):
    run_sql("UPDATE inventory SET stock_quantity = 3 WHERE name = 'donut_piece'")
    money = balance()
    waiting = [place(client, ("donut", 1)) for _ in range(8)]
    with ThreadPoolExecutor(8) as pool:
        codes = sorted(pool.map(lambda o: pay(client, o).status_code, waiting))
    assert codes == [200] * 3 + [409] * 5
    assert stock("donut_piece") == 0
    assert round(balance() - money, 2) == round(3 * 2.59, 2)


def test_validation_and_expiry(client):
    bad = {"customer": {"name": "Sam"}}
    for info in ([], [{"item_name": "Latte", "quantity": 0}], [{"item_name": "Latte", "quantity": 21}]):
        assert client.post("/orders", json={**bad, "order_info": info}).status_code == 422
    unknown = client.post("/orders", json={**bad, "order_info": [{"item_name": "Gold", "quantity": 1}]})
    assert unknown.status_code == 400
    assert client.get("/orders/track/not-a-token").status_code == 404

    order = place(client, ("Latte", 1))
    assert pay(client, order, "bitcoin").status_code == 422
    run_sql("UPDATE orders SET timestamp = timestamp - INTERVAL '31 minutes' WHERE order_id = %s", (order["order_id"],))
    assert pay(client, order).status_code == 409


def test_customers_are_stored_and_reused_without_being_renamed(client):
    place(client, ("Latte", 1), name="Sam", email="sam@example.com")
    second = place(client, ("Latte", 1), name="Impostor", email="SAM@example.com")
    assert run_sql("SELECT name FROM customer") == [("Sam",)]
    assert "customer_name" not in client.get(f"/orders/track/{second['tracking_token']}").json()
