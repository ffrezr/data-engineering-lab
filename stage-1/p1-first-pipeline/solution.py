"""The pipeline of this post with one idea changed: it copies the whole table, or nothing.

    python solution.py

With a table this small, a full copy costs nothing, and it can't miss a change, a deletion, or a
row that arrives late. Post 4.2 looks at the moment when that stops being true.
"""

import duckdb
import psycopg

# 1. Read everything. If this fails, the warehouse still has yesterday's copy
with psycopg.connect() as app:
    rows = app.execute(
        """
        SELECT registration_id, races.name, runner_id, status, price,
               registrations.currency, created_at
        FROM registrations
        JOIN races USING (race_id)
        ORDER BY registration_id
        """
    ).fetchall()

# 2. Replace the copy in one transaction: nobody sees it halfway, and running it twice changes nothing
warehouse = duckdb.connect("warehouse.duckdb")
warehouse.execute("BEGIN")
warehouse.execute(
    """
    CREATE OR REPLACE TABLE registrations (
        registration_id  integer PRIMARY KEY,
        race             text NOT NULL,
        runner_id        integer NOT NULL,
        status           text NOT NULL,
        amount           decimal(12, 2),  -- empty when a sponsor gives the entry away
        currency         text NOT NULL,
        created_at       timestamptz NOT NULL
    )
    """
)
warehouse.executemany("INSERT INTO registrations VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
warehouse.execute("COMMIT")

print(f"Copied {len(rows)} registrations")

# 3. Pesos and yen don't add up, so there is one total for each currency
for currency, money in warehouse.execute(
    "SELECT currency, sum(amount) FROM registrations WHERE status = 'paid' GROUP BY currency ORDER BY currency"
).fetchall():
    print(f"  {currency} {money:>12,.2f}")
