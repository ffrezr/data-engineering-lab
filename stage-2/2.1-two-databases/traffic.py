"""How long the app waits while other people analyze the same database.

    python traffic.py
"""

import threading
import time

import psycopg

SECONDS = 8
QUESTION = "SELECT km, round(avg(split_seconds), 1) FROM readings GROUP BY km ORDER BY km"


def use_the_app(seconds):
    """Save one reading and show one runner's history, again and again. Gives back the waits, in order."""
    waits = []
    with psycopg.connect(autocommit=True) as app:
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            runner_id = len(waits) * 7919 % 200_000 + 1
            started = time.perf_counter()
            app.execute("INSERT INTO incoming VALUES (%s, 1, 300)", [runner_id])
            app.execute("SELECT race_id, km, read_at FROM readings WHERE runner_id = %s", [runner_id]).fetchall()
            waits.append((time.perf_counter() - started) * 1000)
    return sorted(waits)


def analyze(stop, answers):
    with psycopg.connect(autocommit=True) as app:
        while not stop.is_set():
            app.execute(QUESTION).fetchall()
            answers.append(1)


# This part doesn't count. It brings the data to memory, so that the three rounds start in the same way
with psycopg.connect() as app:
    app.execute(QUESTION)
use_the_app(SECONDS)

print("People analyzing   Requests of the app   Half took under   Slowest 1% over")
for people in (0, 1, 4):
    stop, answers = threading.Event(), []
    analysts = [threading.Thread(target=analyze, args=(stop, answers)) for _ in range(people)]
    for analyst in analysts:
        analyst.start()
    waits = use_the_app(SECONDS)
    stop.set()
    for analyst in analysts:
        analyst.join()
    half, slowest = waits[len(waits) // 2], waits[int(len(waits) * 0.99)]
    print(f"{people:>16}{len(waits):>22,}{half:>15.1f} ms{slowest:>15.1f} ms")
