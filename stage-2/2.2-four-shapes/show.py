"""Runner 118 in every shape.

    python show.py
"""

import json

import psycopg
import pymongo
import redis

db = psycopg.connect()
runners = pymongo.MongoClient("mongodb://mongo").races.runners
store = redis.Redis(host="redis", decode_responses=True)

print("TABLES")
for table in ("runners", "results", "splits"):
    rows = db.execute(f"SELECT * FROM {table} WHERE runner_id = 118 ORDER BY 1, 2, 3").fetchall()
    print(f"  {table:<8} {', '.join(str(value) for value in rows[0])}   (1 of {len(rows)})")

print("\nDOCUMENT")
document = json.dumps(runners.find_one(118), default=str, indent=2).splitlines()
print("\n".join(document[:12]))
print(f"  ... and {len(document) - 12} more lines")

print("\nKEY AND VALUE")
print(f"  last:118   {store.get('last:118')}")

print("\nTIME SERIES")
points = store.ts().range("crossings:8:10", "-", "+", count=2)
print(f"  crossings:8:10   {', '.join(f'({at}, {chips:g})' for at, chips in points)} ...")
