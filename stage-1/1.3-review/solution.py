"""The exercise of post 1.3: the same file, without its first "no" of each undercurrent.

    python solution.py

It takes the connection from the environment, and the distance of each race from one place.
"""

import csv
import os

import psycopg

DISTANCE_KM = {"Mumbai First Light 10K": 10, "Casablanca Lighthouse Half": 21.097}


def clock(seconds: float) -> str:
    """4367 -> 1:12:47"""
    minutes, seconds = divmod(round(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02}:{seconds:02}"


def public_row(race, bib, full_name, seconds):
    """What anyone can see on the website: no phone numbers, and nobody goes missing."""
    if seconds is None:
        return [race, bib, full_name, "not finished", ""]
    return [race, bib, full_name, clock(seconds), clock(seconds / DISTANCE_KM[race])]


def main():
    with psycopg.connect() as conn:
        rows = conn.execute("SELECT race, bib, full_name, seconds FROM finishers ORDER BY race, seconds").fetchall()

    # The website keeps the old file until the new one is complete
    with open("results.csv.tmp", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["race", "bib", "name", "time", "pace_per_km"])
        writer.writerows(public_row(*row) for row in rows)
    os.replace("results.csv.tmp", "results.csv")

    print(f"Wrote {len(rows)} runners to results.csv")


if __name__ == "__main__":
    main()
