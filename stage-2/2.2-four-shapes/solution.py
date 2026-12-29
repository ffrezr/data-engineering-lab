"""The exercise of post 2.2: look at the types first, and then load every result into one table.

    python solution.py
"""

import psycopg
import pymongo

runners = pymongo.MongoClient("mongodb://mongo").races.runners

print("What is in races.seconds?")
for kind in runners.aggregate(
    [
        {"$unwind": "$races"},
        {"$group": {"_id": {"$type": "$races.seconds"}, "results": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]
):
    print(f"  {kind['_id']:<8} {kind['results']:>6,}")


def in_seconds(value):
    """The old version of the app says 2512, and the new one says "0:41:52"."""
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        hours, minutes, seconds = map(int, value.split(":"))
        return hours * 3600 + minutes * 60 + seconds
    raise ValueError(f"There's a third way to write a time: {value!r}")  # Better to stop than to guess


with psycopg.connect() as db:
    db.execute("DROP TABLE IF EXISTS club_results")
    db.execute("CREATE TABLE club_results (club text NOT NULL, seconds int NOT NULL)")
    with db.cursor().copy("COPY club_results FROM STDIN") as copy:
        for runner in runners.find({}, {"club": 1, "races.seconds": 1}):
            for race in runner["races"]:
                copy.write_row((runner["club"], in_seconds(race["seconds"])))
    print("\nThe clubs, with every result")
    for club, results, average in db.execute(
        """
        SELECT club, count(*), to_char(make_interval(secs => round(avg(seconds))), 'FMHH24:MI:SS')
        FROM club_results GROUP BY club ORDER BY avg(seconds)
        """
    ):
        print(f"  {club:<22} {results:>6,}   {average}")
