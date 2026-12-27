"""Compare query plans with and without the indexes in 003_indexes.sql.

Loads SYNTHETIC data into a disposable database (its name must end in _bench;
its public schema is wiped). Results describe this data set on this machine only.

    BENCH_DATABASE_URL=postgresql://postgres@localhost:5432/coffeehouse_bench \
        python database/benchmark.py
"""
import json
import os
import re
import statistics
import sys
from pathlib import Path
from urllib.parse import urlsplit

import psycopg2

from migrate import migrate

ORDERS = 200_000
EXTRA_MENU_ITEMS = 5_000
RUNS = 7

LOAD = f"""
INSERT INTO menuItem (name, type, size, price, hot_or_cold, is_gluten_free)
SELECT 'bench item ' || g, 'coffee', 'small', 3, 'hot', g % 20 = 0 FROM generate_series(1, {EXTRA_MENU_ITEMS}) g;

TRUNCATE order_update, refil_update, transactions, customer_orders, orders RESTART IDENTITY CASCADE;

-- About three years of history, plus 25 orders still in the barista queue.
INSERT INTO orders (timestamp, paid_at, total_amt, payment_method, status, stock_returned)
SELECT t, t, 8, 'cash', CASE WHEN g > {ORDERS} - 25 THEN 'paid' ELSE 'completed' END, FALSE
FROM (SELECT g, CURRENT_TIMESTAMP - ({ORDERS} - g) * INTERVAL '8 minutes' AS t
      FROM generate_series(1, {ORDERS}) g) s;

INSERT INTO customer_orders (order_id, menu_item, item_quant, unit_price, unit_cost)
SELECT o.order_id, 'bench item ' || (1 + (o.order_id * 7 + n * 13) % {EXTRA_MENU_ITEMS}), 1, 4, 1
FROM orders o CROSS JOIN generate_series(1, 2) n;

INSERT INTO transactions (timestamp, type, amount, balance)
SELECT paid_at, 'order', total_amt, 10000 FROM orders ORDER BY order_id;
INSERT INTO order_update (trans_id, order_id) SELECT g, g FROM generate_series(1, {ORDERS}) g;
"""

QUERIES = {
    "Barista queue": "SELECT * FROM orders WHERE status IN ('paid','preparing') ORDER BY paid_at, order_id",
    "Orders paid in last 7 days": "SELECT count(*), sum(total_amt) FROM orders WHERE paid_at >= CURRENT_DATE - 7",
    "Current-month report": "SELECT * FROM report_current_month()",
    "Ledger, last 7 days": "SELECT sum(amount) FROM transactions WHERE timestamp >= CURRENT_DATE - 7",
    "Sales of one item": "SELECT sum(item_quant) FROM customer_orders WHERE menu_item = 'bench item 42'",
    "Ledger entry for an order": "SELECT trans_id FROM order_update WHERE order_id = 123456",
    "Gluten-free menu": "SELECT * FROM menuItem WHERE is_gluten_free ORDER BY name",
}


def measure(cur, sql):
    times, node = [], ""
    for _ in range(RUNS):
        cur.execute("EXPLAIN (ANALYZE, FORMAT JSON) " + sql)
        plan = cur.fetchone()[0][0]
        times.append(plan["Execution Time"])
        indexes = sorted(set(re.findall(r'"Index Name": "([^"]+)"', json.dumps(plan))))
        node = ", ".join(indexes) or plan["Plan"]["Node Type"]
    return statistics.median(times), node


def main():
    url = os.environ.get("BENCH_DATABASE_URL", "")
    if not urlsplit(url).path.endswith("_bench"):
        sys.exit("Set BENCH_DATABASE_URL to a disposable database whose name ends in _bench")
    index_sql = (Path(__file__).parent / "migrations" / "003_indexes.sql").read_text(encoding="utf-8")
    index_names = re.findall(r"CREATE INDEX (\w+)", index_sql)

    conn = psycopg2.connect(url)
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public")
    migrate(url, init=True)
    with conn.cursor() as cur:
        cur.execute(LOAD)
        cur.execute("VACUUM ANALYZE")
        cur.execute("SELECT current_setting('server_version')")
        print(f"PostgreSQL {cur.fetchone()[0]}, {ORDERS:,} synthetic orders, "
              f"{EXTRA_MENU_ITEMS:,} extra menu items, median of {RUNS} runs\n")

    conn.autocommit = False
    with conn.cursor() as cur:
        indexed = {name: measure(cur, sql) for name, sql in QUERIES.items()}
        cur.execute("DROP INDEX " + ", ".join(index_names))
        plain = {name: measure(cur, sql) for name, sql in QUERIES.items()}
    conn.rollback()  # restores the indexes
    conn.close()

    print("| Query | Without (ms) | With (ms) | Index used |\n|---|---:|---:|---|")
    for name in QUERIES:
        with_ms, node = indexed[name]
        print(f"| {name} | {plain[name][0]:.2f} | {with_ms:.2f} | {node} |")


if __name__ == "__main__":
    main()
