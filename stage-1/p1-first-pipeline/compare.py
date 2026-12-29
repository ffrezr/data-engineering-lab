"""What the app has against what the warehouse has."""

import duckdb
import psycopg

with psycopg.connect() as app:
    in_app = dict(app.execute("SELECT registration_id, status FROM registrations").fetchall())

in_warehouse = duckdb.connect("warehouse.duckdb", read_only=True).execute(
    "SELECT registration_id, status FROM registrations"
).fetchall()

copied = dict(in_warehouse)
print(f"The app has {len(in_app)} registrations, and the warehouse has {len(in_warehouse)} rows")
print(f"  In the warehouse more than once:     {len(in_warehouse) - len(copied)}")
print(f"  In the app, never copied:            {len(in_app.keys() - copied.keys())}")
print(f"  In the warehouse, not in the app:    {len(copied.keys() - in_app.keys())}")
print(f"  With another status in the app:      {sum(in_app.get(key, status) != status for key, status in copied.items())}")
