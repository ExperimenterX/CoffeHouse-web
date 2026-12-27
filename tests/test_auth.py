from conftest import ALICE, BOB, login

MANAGER_ROUTES = [
    ("get", "/baristas"), ("get", "/managers"), ("get", "/promotions"), ("get", "/reports/dashboard"),
    ("get", "/reports/verbose/sales?start_date=2026-01-01&end_date=2026-01-31"),
    ("get", "/schedules/hours?start_date=2026-01-01&end_date=2026-01-31"),
    ("post", "/employees"), ("post", "/refill"), ("post", "/promotions"),
    ("delete", f"/employees/{BOB}"), ("post", f"/employees/{ALICE}/credentials"),
    ("put", f"/employees/{BOB}/schedule"), ("patch", "/restock-requests/1"),
    ("patch", "/menuitems/Latte/dietary"),
]
STAFF_ROUTES = [
    ("get", "/orders/queue"), ("get", "/inventory"), ("get", "/restock-requests"),
    ("patch", "/orders/1/status"),
]

NEW_HIRE = {
    "ssn": "222-33-4444", "name": "Nina O'Neil", "email": "nina@coffee.com", "salary": 41000,
    "days_working": ["Monday"], "start_time": "09:00", "end_time": "17:00",
}


def test_anonymous_requests_are_rejected(client):
    for method, path in MANAGER_ROUTES + STAFF_ROUTES:
        assert client.request(method, path).status_code == 401, path


def test_barista_cannot_use_manager_routes(client, barista):
    for method, path in MANAGER_ROUTES:
        body = None
        if method in ("post", "put", "patch"):
            body = {**NEW_HIRE, "item_name": "milk", "quantity": 1, "action": "approve",
                    "description": "x", "discount": 5, "items": ["Latte"],
                    "is_gluten_free": True, "is_vegan": True, "contains_dairy": False}
        response = client.request(method, path, headers=barista, json=body)
        assert response.status_code == 403, f"{path}: {response.text}"


def test_barista_sees_stock_but_not_cost(client, barista, manager):
    assert "price" not in client.get("/inventory", headers=barista).json()[0]
    assert "price" in client.get("/inventory", headers=manager).json()[0]


def test_enrolment_issues_one_time_password_and_stores_only_a_hash(client, manager):
    from conftest import run_sql

    created = client.post("/employees", headers=manager, json=NEW_HIRE)
    assert created.status_code == 201, created.text
    temp = created.json()["temporary_password"]
    stored = run_sql("SELECT password_hash FROM account WHERE employee_ssn = %s", (NEW_HIRE["ssn"],))[0][0]
    assert stored.startswith("$2") and temp not in stored
    assert run_sql("SELECT manager_ssn FROM employee WHERE ssn = %s", (NEW_HIRE["ssn"],))[0][0] == ALICE

    headers = login(client, "NINA@coffee.com", temp)
    assert client.get("/orders/queue", headers=headers).status_code == 403  # must change first
    weak = client.post("/auth/change-password", headers=headers,
                       json={"current_password": temp, "new_password": "short"})
    assert weak.status_code == 422
    changed = client.post("/auth/change-password", headers=headers,
                          json={"current_password": temp, "new_password": "a-much-better-one"})
    assert changed.status_code == 200
    assert client.get("/orders/queue", headers=headers).status_code == 401  # old token revoked
    fresh = {"Authorization": f"Bearer {changed.json()['access_token']}"}
    assert client.get("/orders/queue", headers=fresh).status_code == 200
    assert client.post("/employees", headers=manager, json=NEW_HIRE).status_code == 409


def test_bad_logins_and_tokens(client, manager):
    for email, password in [("alice@coffee.com", "wrong"), ("nobody@coffee.com", "wrong")]:
        response = client.post("/auth/login", json={"email": email, "password": password})
        assert response.status_code == 401
        assert response.json()["detail"] == "Incorrect email or password"
    assert client.get("/baristas", headers={"Authorization": "Bearer nonsense"}).status_code == 401


def test_login_is_rate_limited(client):
    codes = [client.post("/auth/login", json={"email": "a@b.com", "password": "x"}).status_code for _ in range(12)]
    assert codes[-1] == 429


def test_reset_and_deactivation_end_sessions(client, manager, barista):
    client.post(f"/employees/{BOB}/credentials", headers=manager)
    assert client.get("/orders/queue", headers=barista).status_code == 401

    assert client.delete(f"/employees/{BOB}", headers=manager).status_code == 200
    bob = next(b for b in client.get("/baristas", headers=manager).json() if b["ssn"] == BOB)
    assert bob["is_active"] is False and bob["has_account"] is False and bob["shifts"] == []
    assert client.delete(f"/employees/{ALICE}", headers=manager).status_code == 409
    assert client.delete("/employees/444-55-6666", headers=manager).status_code == 409  # owner


def test_manager_relationship_rules(client, manager):
    assert client.patch(f"/employees/{BOB}", headers=manager,
                        json={"manager_ssn": "111-22-3333"}).status_code == 400
    assert client.patch(f"/employees/{ALICE}", headers=manager,
                        json={"manager_ssn": "444-55-6666"}).status_code == 200
    cycle = client.patch("/employees/444-55-6666", headers=manager, json={"manager_ssn": ALICE})
    assert cycle.status_code == 400
    assert client.patch(f"/employees/{BOB}", headers=manager,
                        json={"manager_ssn": "444-55-6666", "salary": 46000}).status_code == 200
