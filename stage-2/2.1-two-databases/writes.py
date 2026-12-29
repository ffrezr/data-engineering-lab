"""The other half of the comparison: save readings one by one, as the mats send them.

    python writes.py
"""

import time
from concurrent.futures import ThreadPoolExecutor

import duckdb
import psycopg

READINGS = 2_000
TABLE = "CREATE TABLE incoming (runner_id integer, km smallint, split_seconds numeric(6, 1))"


def save_all(connection, placeholder):
    """Every reading is its own transaction: when the mat gets the answer, the reading is safe on disk."""
    for number in range(READINGS):
        values = ", ".join([placeholder] * 3)
        connection.execute(f"INSERT INTO incoming VALUES ({values})", [number, number % 10 + 1, 300])


def report(name, started, readings):
    seconds = time.perf_counter() - started
    print(f"{name:<34}{readings / seconds:>8,.0f} readings per second")


with psycopg.connect(autocommit=True) as app:
    app.execute("SET client_min_messages = warning")
    app.execute("DROP TABLE IF EXISTS incoming")
    app.execute(TABLE)
    started = time.perf_counter()
    save_all(app, "%s")
    report("PostgreSQL, one mat", started, READINGS)


def mat(_):
    with psycopg.connect(autocommit=True) as app:
        save_all(app, "%s")


started = time.perf_counter()
with ThreadPoolExecutor(10) as mats:
    list(mats.map(mat, range(10)))
report("PostgreSQL, ten mats at once", started, 10 * READINGS)

warehouse = duckdb.connect("/lab/data/incoming.duckdb")
warehouse.execute("DROP TABLE IF EXISTS incoming")
warehouse.execute(TABLE)
started = time.perf_counter()
save_all(warehouse, "?")
report("DuckDB, one mat", started, READINGS)
