"""Tests run against a real PostgreSQL database that is WIPED for every test.

    TEST_DATABASE_URL=postgresql://postgres@localhost:5432/coffeehouse_test pytest
"""
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

import psycopg2
import pytest

URL = os.environ.get("TEST_DATABASE_URL", "")
if not urlsplit(URL).path.endswith("_test"):
    pytest.exit("Set TEST_DATABASE_URL to a disposable database whose name ends in _test", 1)

# Set before the app is imported; these override anything in backend/.env.
os.environ.update(
    DATABASE_URL=URL, JWT_SECRET="test-only-secret-" + "x" * 32, OPENAI_API_KEY="",
    SHOP_TIMEZONE="America/Chicago",
)
BACKEND = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BACKEND), str(BACKEND / "database")]

from fastapi.testclient import TestClient  # noqa: E402

from app.cli import create_manager  # noqa: E402
from app.core.ratelimit import RateLimiter  # noqa: E402
from app.db.dbclient import SessionLocal, engine  # noqa: E402
from main import app  # noqa: E402
from migrate import migrate  # noqa: E402

ALICE, BOB = "123-45-6789", "987-65-4321"
MANAGER_PASSWORD = "manager-test-password"


def run_sql(sql: str, params=None):
    conn = psycopg2.connect(URL)
    try:
        with conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else None
    finally:
        conn.close()


@pytest.fixture(autouse=True)
def database():
    engine.dispose()
    run_sql("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
    migrate(URL, init=True)
    RateLimiter.reset_all()
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def login(client, email, password) -> dict:
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def manager(client):
    with SessionLocal() as db:
        create_manager(db, "alice@coffee.com", MANAGER_PASSWORD)
    return login(client, "alice@coffee.com", MANAGER_PASSWORD)


@pytest.fixture
def barista(client, manager):
    """Bob, with credentials issued by the manager and the first-login change done."""
    temp = client.post(f"/employees/{BOB}/credentials", headers=manager).json()["temporary_password"]
    headers = login(client, "bob@coffee.com", temp)
    changed = client.post("/auth/change-password", headers=headers,
                          json={"current_password": temp, "new_password": "barista-test-password"})
    return {"Authorization": f"Bearer {changed.json()['access_token']}"}


def place(client, *items, name="Sam", email=None) -> dict:
    response = client.post("/orders", json={
        "order_info": [{"item_name": n, "quantity": q} for n, q in items],
        "customer": {"name": name, "email": email},
    })
    assert response.status_code == 201, response.text
    return response.json()


def pay(client, order, method="cash"):
    return client.post(f"/orders/track/{order['tracking_token']}/pay", json={"payment_method": method})


def stock(name) -> float:
    return float(run_sql("SELECT stock_quantity FROM inventory WHERE name = %s", (name,))[0][0])


def balance() -> float:
    return float(run_sql("SELECT balance FROM transactions ORDER BY trans_id DESC LIMIT 1")[0][0])
