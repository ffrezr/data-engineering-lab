"""Copy one day of registrations from the app to the warehouse, and answer three questions.

    python pipeline.py 2026-03-02
"""

import sys

import duckdb
import psycopg

day = sys.argv[1]

# 1. Read the day from the app's database
with psycopg.connect() as app:
    rows = app.execute(
        """
        SELECT registration_id, races.name, runner_id, status, amount,
               registrations.currency, created_at
        FROM registrations
        JOIN races USING (race_id)
        WHERE created_at::date = %s
        ORDER BY registration_id
        """,
        [day],
    ).fetchall()

# 2. Write it in the warehouse
warehouse = duckdb.connect("warehouse.duckdb")
warehouse.execute(
    """
    CREATE TABLE IF NOT EXISTS registrations (
        registration_id  integer,
        race             text,
        runner_id        integer,
        status           text,
        amount           decimal(12, 2) NOT NULL,
        currency         text,
        created_at       timestamptz
    )
    """
)
for row in rows:
    warehouse.execute("INSERT INTO registrations VALUES (?, ?, ?, ?, ?, ?, ?)", row)

print(f"{day}: copied {len(rows)} registrations")

# 3. Answer three questions
for question, query in {
    "How many registrations are there?": "SELECT count(*) FROM registrations",
    "Which race has the most?": "SELECT race FROM registrations GROUP BY race ORDER BY count(*) DESC, race LIMIT 1",
    "How much money came in?": "SELECT format('{:,.2f}', sum(amount)) FROM registrations WHERE status = 'paid'",
}.items():
    print(f"  {question:<35}{warehouse.execute(query).fetchone()[0]}")
