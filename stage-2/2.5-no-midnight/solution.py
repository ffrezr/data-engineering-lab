"""The exercise of post 2.5: the Berlin race, where the clock shows 02:15 twice.

Both runners have the same two times in the table. Python has to choose one of the two instants,
and `fold` says which. Nothing in the data can tell which one is right.
"""

from datetime import UTC
from zoneinfo import ZoneInfo

import psycopg

BERLIN = ZoneInfo("Europe/Berlin")

with psycopg.connect() as app:
    rows = app.execute("SELECT bib, started, finished FROM night_race WHERE city = 'Berlin' ORDER BY bib").fetchall()

for bib, started, finished in rows:
    first, second = (
        finished.replace(tzinfo=BERLIN, fold=fold).astimezone(UTC) - started.replace(tzinfo=BERLIN).astimezone(UTC)
        for fold in (0, 1)
    )
    print(f"Bib {bib:<3} {first}" + (f" or {second}" if first != second else ""))
