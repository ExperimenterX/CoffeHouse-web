"""Apply database migrations.

    python database/migrate.py          upgrade an existing CoffeeHouse database
    python database/migrate.py --init   also create the baseline schema and demo data
                                        in an EMPTY database

DATABASE_URL is read from the environment or backend/.env.
"""
import argparse
import os
import sys
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
BASELINE = HERE.parent.parent / "schema.sql"


def normalise_url(url: str) -> str:
    # psycopg2 does not understand SQLAlchemy driver suffixes.
    return url.replace("postgresql+psycopg2://", "postgresql://", 1)


def migrate(url: str, init: bool = False) -> list[str]:
    applied_now = []
    conn = psycopg2.connect(normalise_url(url))
    conn.set_client_encoding("UTF8")
    try:
        # One transaction: a failed migration leaves the database unchanged.
        with conn, conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(hashtext('coffeehouse_migrate'))")
            cur.execute("SELECT to_regclass('public.employee') IS NOT NULL")
            has_baseline = cur.fetchone()[0]
            seed = False
            if not has_baseline:
                if not init:
                    raise SystemExit("Database is empty. Re-run with --init to create it.")
                # schema.sql begins with DROP SCHEMA, so require a truly empty schema.
                cur.execute(
                    "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE n.nspname = 'public'"
                )
                if cur.fetchone()[0]:
                    raise SystemExit("Schema 'public' is not empty; refusing to run schema.sql.")
                cur.execute(BASELINE.read_text(encoding="utf-8"))
                applied_now.append(BASELINE.name)
                seed = True

            cur.execute(
                "CREATE TABLE IF NOT EXISTS schema_migrations ("
                "name TEXT PRIMARY KEY, applied_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )
            cur.execute("SELECT name FROM schema_migrations")
            done = {row[0] for row in cur.fetchall()}
            for path in sorted((HERE / "migrations").glob("*.sql")):
                if path.name not in done:
                    cur.execute(path.read_text(encoding="utf-8"))
                    cur.execute("INSERT INTO schema_migrations (name) VALUES (%s)", (path.name,))
                    applied_now.append(path.name)

            if seed:
                cur.execute((HERE / "seed_demo.sql").read_text(encoding="utf-8"))
                applied_now.append("seed_demo.sql")
    finally:
        conn.close()
    return applied_now


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--init", action="store_true")
    args = parser.parse_args()
    load_dotenv(HERE.parent / ".env")
    if not os.environ.get("DATABASE_URL"):
        sys.exit("DATABASE_URL is not set.")
    result = migrate(os.environ["DATABASE_URL"], init=args.init)
    print("Applied: " + ", ".join(result) if result else "Already up to date.")
