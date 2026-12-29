"""The app gets a new version, and 200 fast runners of one club sign up with it.

    python new_version.py

The new version saves every time as text, like "0:41:52", because that's how the screen shows it.
"""

import random
from datetime import timedelta

import psycopg
import pymongo

dice = random.Random("version 2")
new = [
    {
        "_id": runner_id,
        "name": f"Runner {runner_id}",
        "club": "Kilometer Null",
        "races": [{"race_id": race_id, "seconds": str(timedelta(seconds=dice.randint(2300, 2700)))} for race_id in (5, 10)],
    }
    for runner_id in range(5001, 5201)
]

runners = pymongo.MongoClient("mongodb://mongo").races.runners
runners.delete_many({"_id": {"$gt": 5000}})
runners.insert_many(new)
print(f"MongoDB:    {len(new)} new runners saved")

with psycopg.connect() as db:
    try:
        db.execute("INSERT INTO results VALUES (%s, %s, %s)", (5, 118, new[0]["races"][0]["seconds"]))
    except psycopg.Error as error:
        print(f"PostgreSQL: {error.diag.message_primary}")
