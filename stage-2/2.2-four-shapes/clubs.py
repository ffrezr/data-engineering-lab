"""The clubs from the best average time to the worst, asked to the documents.

    python clubs.py
"""

from datetime import timedelta

import pymongo

for club in pymongo.MongoClient("mongodb://mongo").races.runners.aggregate(
    [
        {"$unwind": "$races"},
        {"$group": {"_id": "$club", "seconds": {"$avg": "$races.seconds"}}},
        {"$sort": {"seconds": 1}},
    ]
):
    print(f"{club['_id']:<24} {timedelta(seconds=round(club['seconds']))}")
