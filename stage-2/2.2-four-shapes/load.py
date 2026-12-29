"""The same invented season in four shapes: tables, documents, keys, and time series.

    python load.py

Ten races with a thousand runners each, and ten mats in every race: 100,000 readings.
"""

import json
import random
from datetime import UTC, datetime, timedelta

import psycopg
import pymongo
import redis

from lab.world import CLUBS, FIRST_NAMES, LAST_NAMES

RACES = {race_id: datetime(2026, 1, 4, 8, tzinfo=UTC) + timedelta(weeks=race_id - 1) for race_id in range(1, 11)}


def season():
    """5,000 runners. Every one of them ran two of the ten races."""
    dice = random.Random("season")
    for runner_id in range(1, 5001):
        runner = {
            "runner_id": runner_id,
            "name": f"{dice.choice(FIRST_NAMES)} {dice.choice(LAST_NAMES)}",
            "club": dice.choice(CLUBS),
            "races": [],
        }
        pace = dice.uniform(230, 400)
        first = (runner_id - 1) % 5 + 1
        for race_id in (first, first + 5):
            elapsed, splits = dice.uniform(0, 120), []
            for km in range(1, 11):
                split = pace + 2 * km + dice.uniform(-6, 6)
                elapsed += split
                splits.append({"km": km, "seconds": round(split, 1), "at": RACES[race_id] + timedelta(seconds=round(elapsed))})
            runner["races"].append({"race_id": race_id, "seconds": round(sum(s["seconds"] for s in splits)), "splits": splits})
        yield runner


def as_tables(runners):
    with psycopg.connect() as db:
        db.execute(
            """
            DROP TABLE IF EXISTS splits, results, runners CASCADE;
            CREATE TABLE runners (runner_id int PRIMARY KEY, name text, club text);
            CREATE TABLE results (
                race_id int, runner_id int REFERENCES runners, seconds int, PRIMARY KEY (runner_id, race_id)
            );
            CREATE TABLE splits (
                race_id int, runner_id int, km int, seconds numeric, at timestamptz, PRIMARY KEY (runner_id, race_id, km)
            );
            """
        )
        with db.cursor() as cursor:
            with cursor.copy("COPY runners FROM STDIN") as copy:
                for r in runners:
                    copy.write_row((r["runner_id"], r["name"], r["club"]))
            with cursor.copy("COPY results FROM STDIN") as copy:
                for r in runners:
                    for race in r["races"]:
                        copy.write_row((race["race_id"], r["runner_id"], race["seconds"]))
            with cursor.copy("COPY splits FROM STDIN") as copy:
                for r in runners:
                    for race in r["races"]:
                        for s in race["splits"]:
                            copy.write_row((race["race_id"], r["runner_id"], s["km"], s["seconds"], s["at"]))
    with psycopg.connect(autocommit=True) as db:
        db.execute("VACUUM ANALYZE runners, results, splits")


def as_documents(runners):
    """One document for each runner, with everything that the runner's page shows."""
    collection = pymongo.MongoClient("mongodb://mongo").races.runners
    collection.drop()
    collection.insert_many([{"_id": r["runner_id"], **{k: v for k, v in r.items() if k != "runner_id"}} for r in runners])


def as_keys(runners, store):
    """One key for each question that we know in advance: where did this runner's chip appear last?"""
    with store.pipeline() as pipe:
        for r in runners:
            last = r["races"][-1]
            split = last["splits"][-1]
            pipe.set(f"last:{r['runner_id']}", json.dumps({"race_id": last["race_id"], "km": split["km"], "at": str(split["at"])}))
        pipe.execute()


def as_time_series(runners, store):
    """One series for each mat of each race. Every point says how many chips crossed in that second."""
    crossings = {}
    for r in runners:
        for race in r["races"]:
            for s in race["splits"]:
                point = (f"crossings:{race['race_id']}:{s['km']}", int(s["at"].timestamp() * 1000))
                crossings[point] = crossings.get(point, 0) + 1
    with store.pipeline() as pipe:
        for race_id in RACES:
            for km in range(1, 11):
                pipe.ts().create(f"crossings:{race_id}:{km}", labels={"race_id": race_id, "km": km})
        pipe.execute()
        pipe.ts().madd([(key, at, chips) for (key, at), chips in sorted(crossings.items())])
        pipe.execute()


if __name__ == "__main__":
    runners = list(season())
    as_tables(runners)
    as_documents(runners)
    store = redis.Redis(host="redis", decode_responses=True)
    store.flushdb()
    as_keys(runners, store)
    as_time_series(runners, store)
    print("Ready: 5,000 runners, 10,000 results, and 100,000 readings, in four shapes")
