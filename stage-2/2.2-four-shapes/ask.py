"""Four questions about the same season, each one asked to the shapes that can answer it.

    python ask.py

For every answer it prints the time it took, and how much the database had to read for it.
"""

import time

import psycopg
import pymongo
import redis

db = psycopg.connect(autocommit=True)
races = pymongo.MongoClient("mongodb://mongo").races
store = redis.Redis(host="redis", decode_responses=True)


# Every shape gives two functions: one that asks, and one that says what the database had to read

def tables(query):
    def reads():
        plan = db.execute(f"EXPLAIN (ANALYZE, FORMAT JSON) {query}").fetchone()[0][0]["Plan"]
        return f"{rows_of(plan):,} rows"

    return lambda: db.execute(query).fetchall(), reads


def documents(*steps):
    pipeline = list(steps)

    def reads():
        question = {"aggregate": "runners", "pipeline": pipeline, "cursor": {}}
        plan = races.command("explain", question, verbosity="executionStats")
        opened = find(plan, "totalDocsExamined")
        return f"{opened:,} document{'' if opened == 1 else 's'}"

    return lambda: list(races.runners.aggregate(pipeline)), reads


def keys(name):
    return lambda: store.get(name), lambda: "1 key"


def time_series(name, milliseconds):
    def ask():
        return store.ts().range(name, "-", "+", aggregation_type="sum", bucket_size_msec=milliseconds)

    return ask, lambda: f"{store.ts().info(name).total_samples:,} points"


def rows_of(step):
    """The rows that a query took from its tables, with the ones that it looked at and threw away."""
    if "Plans" in step:
        return sum(rows_of(part) for part in step["Plans"])
    return round((step["Actual Rows"] + step.get("Rows Removed by Filter", 0)) * step["Actual Loops"])


def find(answer, name):
    """The value with that name, however deep it is in MongoDB's answer."""
    if isinstance(answer, dict):
        if name in answer:
            return answer[name]
        answer = list(answer.values())
    if isinstance(answer, list):
        return next((found for part in answer if (found := find(part, name)) is not None), None)


QUESTIONS = {
    "1. Where did the chip of runner 118 appear last?": {
        "tables": tables("SELECT race_id, km, at FROM splits WHERE runner_id = 118 ORDER BY at DESC LIMIT 1"),
        "documents": documents({"$match": {"_id": 118}}, {"$project": {"race": {"$last": "$races"}}}),
        "keys": keys("last:118"),
    },
    "2. What goes on the page of runner 118?": {
        "tables": tables(
            """
            SELECT name, club, race_id, results.seconds, km, splits.seconds
            FROM runners JOIN results USING (runner_id) JOIN splits USING (runner_id, race_id)
            WHERE runner_id = 118 ORDER BY race_id, km
            """
        ),
        "documents": documents({"$match": {"_id": 118}}),
    },
    "3. How many runners crossed km 10 of race 8 in each minute?": {
        "tables": tables(
            """
            SELECT date_trunc('minute', at) AS minute, count(*) FROM splits
            WHERE race_id = 8 AND km = 10 GROUP BY minute ORDER BY minute
            """
        ),
        "documents": documents(
            {"$unwind": "$races"},
            {"$match": {"races.race_id": 8}},
            {"$unwind": "$races.splits"},
            {"$match": {"races.splits.km": 10}},
            {"$group": {"_id": {"$dateTrunc": {"date": "$races.splits.at", "unit": "minute"}}, "runners": {"$sum": 1}}},
            {"$sort": {"_id": 1}},
        ),
        "time series": time_series("crossings:8:10", 60_000),
    },
    "4. Which club has the best average time?": {
        "tables": tables(
            """
            SELECT club, avg(seconds) FROM results JOIN runners USING (runner_id)
            GROUP BY club ORDER BY 2 LIMIT 1
            """
        ),
        "documents": documents(
            {"$unwind": "$races"},
            {"$group": {"_id": "$club", "seconds": {"$avg": "$races.seconds"}}},
            {"$sort": {"seconds": 1}},
            {"$limit": 1},
        ),
    },
}

if __name__ == "__main__":
    for question, shapes in QUESTIONS.items():
        print(f"\n{question}")
        for shape in ("tables", "documents", "keys", "time series"):
            if shape not in shapes:
                print(f"   {shape:<12} can't answer")
                continue
            ask, reads = shapes[shape]
            ask()  # The first time is slower, because the database opens the connection and prepares the query
            started = time.perf_counter()
            for _ in range(20):
                ask()
            milliseconds = (time.perf_counter() - started) * 1000 / 20
            print(f"   {shape:<12} {milliseconds:>7.2f} ms   reads {reads()}")
