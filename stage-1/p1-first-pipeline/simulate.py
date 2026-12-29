"""The race company's app, one day at a time.

    python simulate.py reset    start over: an app with no registrations, and no warehouse
    python simulate.py 1        Monday, March 2, 2026
    ...
    python simulate.py 7        Sunday, March 8, 2026

Everyone who runs this gets the same week. Some days bring a surprise: they are in SOLUTIONS.md.
"""

import random
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import psycopg

from lab.world import CLUBS, FIRST_NAMES, LAST_NAMES, RACES

MONDAY = datetime(2026, 3, 2)
SEED = "registrations 3369"
NEW_PER_DAY = {1: 14, 2: 12, 3: 15, 4: 11, 5: 13, 6: 12, 7: 10}

SCHEMA = """
    DROP TABLE IF EXISTS registrations, runners, races CASCADE;

    CREATE TABLE races (
        race_id    int PRIMARY KEY,
        name       text NOT NULL,
        city       text NOT NULL,
        time_zone  text NOT NULL,
        currency   text NOT NULL,
        fee        numeric(12, 2) NOT NULL
    );

    CREATE TABLE runners (
        runner_id        int PRIMARY KEY,
        full_name        text NOT NULL,
        email            text NOT NULL,
        club             text,
        emergency_phone  text NOT NULL
    );

    CREATE TABLE registrations (
        registration_id  int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        race_id          int NOT NULL REFERENCES races,
        runner_id        int NOT NULL REFERENCES runners,
        status           text NOT NULL,
        amount           numeric(12, 2),
        currency         text NOT NULL,
        created_at       timestamptz NOT NULL
    );
"""


def reset(app):
    app.execute(SCHEMA)
    for race in RACES:
        app.execute(
            "INSERT INTO races VALUES (%s, %s, %s, %s, %s, %s)",
            [race.race_id, race.name, race.city, race.time_zone, race.currency, race.fee],
        )
    dice = random.Random("runners")
    for runner_id in range(1, 61):
        first, last = dice.choice(FIRST_NAMES), dice.choice(LAST_NAMES)
        app.execute(
            "INSERT INTO runners VALUES (%s, %s, %s, %s, %s)",
            [runner_id, f"{first} {last}", f"{first}.{last}@example.com".lower(),
             dice.choice([None, *CLUBS]), f"555-01{runner_id:02}"],
        )
    app.execute("INSERT INTO runners VALUES (99, 'Test Test', 'test@example.com', NULL, '555-0199')")


def register(app, race, runner_id, created_at, status="paid", amount=None):
    price = "price" if column_exists(app, "price") else "amount"
    app.execute(
        f"INSERT INTO registrations (race_id, runner_id, status, {price}, currency, created_at)"
        " VALUES (%s, %s, %s, %s, %s, %s)",
        [race.race_id, runner_id, status, amount, race.currency, created_at],
    )


def column_exists(app, name):
    return app.execute(
        "SELECT 1 FROM information_schema.columns WHERE table_name = 'registrations' AND column_name = %s", [name]
    ).fetchone()


def local_time(race, day, minute):
    """An instant of that day, by the clock on the wall of the race's city."""
    return (MONDAY + timedelta(days=day - 1, minutes=minute)).replace(tzinfo=ZoneInfo(race.time_zone))


def play(app, day):
    if day == 6:
        app.execute("ALTER TABLE registrations RENAME COLUMN amount TO price")

    dice = random.Random(f"{SEED}, day {day}")
    entries = []
    for _ in range(NEW_PER_DAY[day]):
        race = dice.choice(RACES)
        status = "pending" if dice.random() < 0.2 else "paid"
        entries.append((local_time(race, day, dice.randint(10 * 60, 23 * 60 + 30)), race, dice.randint(1, 60), status))

    for position, (created_at, race, runner_id, status) in enumerate(sorted(entries, key=lambda entry: entry[0])):
        # On day 5, a sponsor gives away an entry, and the app saves it without an amount
        free = day == 5 and position == 7
        register(app, race, runner_id, created_at, status, None if free else race.fee)

    if day == 2:
        app.execute("DELETE FROM registrations WHERE registration_id = 5")
    if day == 4:
        app.execute("UPDATE registrations SET status = 'paid' WHERE status = 'pending' AND created_at < '2026-03-04'")
        for minute in (600, 601, 602):
            register(app, RACES[2], 99, local_time(RACES[2], 4, minute), "paid", RACES[2].fee)
    if day == 7:
        # Two paper forms from Thursday, typed in on Sunday with their real date
        for race, runner_id in ((RACES[4], 17), (RACES[4], 31)):
            register(app, race, runner_id, local_time(race, 4, 11 * 60 + runner_id), "paid", race.fee)


if __name__ == "__main__":
    step = sys.argv[1]
    with psycopg.connect() as app:
        app.execute("SET client_min_messages = warning")
        if step == "reset":
            reset(app)
            Path("warehouse.duckdb").unlink(missing_ok=True)
            print("Ready: 6 races, 60 runners, no registrations, and no warehouse")
        else:
            play(app, int(step))
            date = (MONDAY + timedelta(days=int(step) - 1)).date()
            total = app.execute("SELECT count(*) FROM registrations").fetchone()[0]
            print(f"{date:%A, %B} {date.day}. The app has {total} registrations")
