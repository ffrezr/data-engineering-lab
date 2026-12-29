"""Four questions about the same season, each one to four shapes of data.

    python ask.py

It counts what every shape has to read to answer: rows, documents, keys, or points.
"""

import json
import time

import psycopg
import pymongo
import redis

db = psycopg.connect()
runners = pymongo.MongoClient("mongodb://mongo").races.runners
store = redis.Redis(host="redis", decode_responses=True)

RUNNER, RACE = 118, 8


# 1. Where did the chip of runner 118 appear last?

def last_from_tables():
    row = db.execute(
        "SELECT race_id, km, at FROM splits WHERE runner_id = %s ORDER BY at DESC LIMIT 1", [RUNNER]
    ).fetchone()
    return row, "20 rows"


def last_from_documents():
    runner = runners.find_one({"_id": RUNNER}, {"races": {"$slice": -1}})
    race = runner["races"][0]
    return (race["race_id"], race["splits"][-1]["km"], race["splits"][-1]["at"]), "1 document"


def last_from_keys():
    return json.loads(store.get(f"last:{RUNNER}")), "1 key"


# 2. The page of runner 118: name, club, and every race with its splits

def page_from_tables():
    rows = db.execute(
        """
        SELECT name, club, race_id, results.seconds, km, splits.seconds
        FROM runners JOIN results USING (runner_id) JOIN splits USING (runner_id, race_id)
        WHERE runner_id = %s ORDER BY race_id, km
        """,
        [RUNNER],
    ).fetchall()
    return rows[0][:2], "23 rows of 3 tables"


def page_from_documents():
    runner = runners.find_one({"_id": RUNNER})
    return (runner["name"], runner["club"]), "1 document"


# 3. How many runners crossed the mat of km 10 in every minute of race 8?

def minutes_from_tables():
    rows = db.execute(
        "SELECT date_trunc('minute', at), count(*) FROM splits WHERE race_id = %s AND km = 10 GROUP BY 1 ORDER BY 1",
        [RACE],
    ).fetchall()
    return max(rows, key=lambda row: row[1]), "100,000 rows"


def minutes_from_documents():
    rows = list(runners.aggregate([
        {"$unwind": "$races"},
        {"$match": {"races.race_id": RACE}},
        {"$unwind": "$races.splits"},
        {"$match": {"races.splits.km": 10}},
        {"$group": {"_id": {"$dateTrunc": {"date": "$races.splits.at", "unit": "minute"}}, "chips": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]))
    busiest = max(rows, key=lambda row: row["chips"])
    return (busiest["_id"], busiest["chips"]), "5,000 documents"


def minutes_from_time_series():
    points = store.ts().range(f"crossings:{RACE}:10", "-", "+", aggregation_type="sum", bucket_size_msec=60_000)
    return max(points, key=lambda point: point[1]), "1 series"


# 4. Which club has the best average time?

def clubs_from_tables():
    row = db.execute(
        "SELECT club, round(avg(seconds)) FROM results JOIN runners USING (runner_id) GROUP BY club ORDER BY 2 LIMIT 1"
    ).fetchone()
    return row, "10,000 results"


def clubs_from_documents():
    row = next(runners.aggregate([
        {"$unwind": "$races"},
        {"$group": {"_id": "$club", "seconds": {"$avg": "$races.seconds"}}},
        {"$sort": {"seconds": 1}},
        {"$limit": 1},
    ]))
    return (row["_id"], round(row["seconds"])), "5,000 documents"


def ask(question, **shapes):
    print(f"\n{question}")
    for shape, answer in shapes.items():
        if answer is None:
            print(f"  {shape:<13}can't answer with these keys")
            continue
        answer()  # The first time is slower: it opens the connection
        started = time.perf_counter()
        for _ in range(20):
            result, read = answer()
        milliseconds = (time.perf_counter() - started) * 1000 / 20
        print(f"  {shape:<13}{milliseconds:>7.2f} ms   reads {read}")


ask("1. Where did the chip appear last?",
    tables=last_from_tables, documents=last_from_documents, keys=last_from_keys, time_series=None)
ask("2. What goes on the runner's page?",
    tables=page_from_tables, documents=page_from_documents, keys=None, time_series=None)
ask("3. How many crossed km 10 every minute?",
    tables=minutes_from_tables, documents=minutes_from_documents, keys=None, time_series=minutes_from_time_series)
ask("4. Which club has the best average?",
    tables=clubs_from_tables, documents=clubs_from_documents, keys=None, time_series=None)
