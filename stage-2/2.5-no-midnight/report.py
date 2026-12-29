"""Sign-ups by local day in six cities. After the day when each race closes, there must be none."""

from collections import Counter
from importlib.resources import files
from pathlib import Path
from zoneinfo import TZPATH, ZoneInfo

import psycopg

# Python looks for the list of time zones in these folders, and then in the tzdata package
folders = [Path(folder) for folder in TZPATH] + [files("tzdata") / "zoneinfo"]
folder = next(folder for folder in folders if folder.is_dir())
version = (folder / "tzdata.zi").read_text().split()[2]  # The file starts with "# version 2026f"
print(f"List of time zones: {version}\n")

with psycopg.connect() as app:
    rows = app.execute(
        "SELECT city, time_zone, closes_on, created_at FROM sign_ups JOIN cities USING (city) ORDER BY closes_on"
    ).fetchall()

on_time, late = Counter(), Counter()
for city, time_zone, closes_on, created_at in rows:
    local_date = created_at.astimezone(ZoneInfo(time_zone)).date()
    (late if local_date > closes_on else on_time)[city] += 1

print(f"{'City':<12}{'Until it closed':>16}{'After it closed':>18}")
for city in on_time:
    print(f"{city:<12}{on_time[city]:>16}{late[city]:>18}")
