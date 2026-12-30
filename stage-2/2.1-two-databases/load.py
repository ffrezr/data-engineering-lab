"""Put the same ten million chip readings in DuckDB and in PostgreSQL.

    python load.py
"""

import time
from pathlib import Path

import duckdb
import psycopg

DATA = Path("/lab/data")
HERE = Path(__file__).parent


def step(text, started):
    print(f"{text:<42}{time.perf_counter() - started:>6.1f} s")


started = time.perf_counter()
(DATA / "readings.duckdb").unlink(missing_ok=True)
warehouse = duckdb.connect(DATA / "readings.duckdb")
warehouse.execute((HERE / "readings.sql").read_text())
step("10,000,000 readings in DuckDB", started)

started = time.perf_counter()
file = DATA / "readings.csv"
warehouse.execute(f"COPY readings TO '{file}' (HEADER false)")
with psycopg.connect() as app:
    app.execute(
        """
        DROP TABLE IF EXISTS readings;
        CREATE TABLE readings (
            reading_id     bigint PRIMARY KEY,
            race_id        integer NOT NULL,
            runner_id      integer NOT NULL,
            chip           text NOT NULL,
            km             smallint NOT NULL,
            read_at        timestamptz NOT NULL,
            split_seconds  numeric(6, 1) NOT NULL,
            signal         smallint NOT NULL
        );
        """
    )
    with open(file, "rb") as source, app.cursor().copy("COPY readings FROM STDIN (FORMAT csv)") as copy:
        while block := source.read(1 << 20):
            copy.write(block)
file.unlink()
step("The same readings in PostgreSQL", started)

# PostgreSQL does two things on its own a bit later: it updates its statistics, and it finishes writing
# to disk. Doing both now makes every run the same, because nothing else is working while we measure
started = time.perf_counter()
with psycopg.connect(autocommit=True) as app:
    app.execute("VACUUM ANALYZE readings")
    app.execute("CHECKPOINT")
    size = app.execute("SELECT pg_size_pretty(pg_table_size('readings'))").fetchone()[0]
step("Statistics, and the last of it to disk", started)

warehouse.close()
print(f"\nSize in PostgreSQL: {size}")
print(f"Size in DuckDB:     {(DATA / 'readings.duckdb').stat().st_size / 1024**2:.0f} MB")
