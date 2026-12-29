"""The check of stage 2: python -m pytest stage-2

Post 2.1 isn't here, because its result is a measurement of your computer.
"""

import os
import subprocess
import sys
import time

import httpx
import pymongo
import pytest
import redis


def numbers(text):
    return [line.split()[-1] for line in text.splitlines()[1:]]


SAME_ANSWERS = """python - <<'END'
import json
from ask import QUESTIONS

last, page, minutes, clubs = [{shape: ask() for shape, (ask, reads) in shapes.items()} for shapes in QUESTIONS.values()]

race, key = last["documents"][0]["race"], json.loads(last["keys"])
assert last["tables"][0][:2] == (race["race_id"], race["splits"][-1]["km"]) == (key["race_id"], key["km"])
assert page["tables"][0][:2] == (page["documents"][0]["name"], page["documents"][0]["club"])
in_tables = [runners for minute, runners in minutes["tables"]]
assert in_tables == [minute["runners"] for minute in minutes["documents"]] == [runners for at, runners in minutes["time series"]]
assert clubs["tables"][0][0] == clubs["documents"][0]["_id"]
END"""


def the_other_databases_are_open():
    try:
        pymongo.MongoClient("mongodb://mongo", serverSelectionTimeoutMS=1000).admin.command("ping")
        return redis.Redis(host="redis", socket_connect_timeout=1).ping()
    except (pymongo.errors.PyMongoError, redis.RedisError):
        return False


def test_the_four_shapes_give_the_same_answers(post):
    if not the_other_databases_are_open():
        pytest.skip("Post 2.2 needs MongoDB and Redis: docker compose --profile nosql up -d --wait")
    run = post("stage-2/2.2-four-shapes")
    run("python load.py")
    run(SAME_ANSWERS)
    before = run("python clubs.py")
    assert "invalid input syntax" in run("python new_version.py")
    assert run("python clubs.py") == before
    solution = run("python solution.py").splitlines()
    assert solution[2].split() == ["string", "400"]
    assert solution[5].split()[:2] == before.splitlines()[-1].split()[:2] == ["Kilometer", "Null"]


def test_the_table_keeps_one_version_and_the_log_keeps_three(post):
    run = post("stage-2/2.3-what-it-forgets")
    run("psql -f start.sql")
    run("""psql -c "SELECT pg_create_logical_replication_slot('lab', 'test_decoding')" """)
    run("psql -f changes.sql")
    changes = """psql -Atc "SELECT data FROM pg_logical_slot_get_changes('lab', NULL, NULL) WHERE data LIKE 'table%'" """
    try:
        assert run('psql -Atc "SELECT count(*) FROM entries"').strip() == "1"
        assert [line.split()[2] for line in run(changes).splitlines()] == ["INSERT:", "UPDATE:", "UPDATE:"]
        run('psql -c "DELETE FROM entries"')
        assert run(changes).split()[2:] == ["DELETE:", "entry_id[integer]:1"]
    finally:
        run("""psql -c "SELECT pg_drop_replication_slot('lab')" """)
    run("psql -f events.sql")
    assert "Hana Silva | 10K      | paid" in run("psql -f solution.sql")


@pytest.fixture
def api():
    os.environ.setdefault("API_KEY", "only-for-the-check")
    server = subprocess.Popen(
        [sys.executable, "stage-2/2.4-read-an-api/server.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    for _ in range(50):
        try:
            httpx.get("http://localhost:8000/registrations/ids")
            break
        except httpx.TransportError:
            time.sleep(0.2)
    yield
    server.terminate()


def test_pages_lose_rows_and_the_cursor_does_not(post, api):
    run = post("stage-2/2.4-read-an-api")
    assert "Done: 800 registrations" in run("python by_page.py")
    assert numbers(run("python compare.py")) == ["3", "206", "1"]
    assert "Done: 1002 registrations" in run("python by_cursor.py")
    assert numbers(run("python compare.py")) == ["0", "0", "0"]


def test_the_day_without_midnight(post):
    run = post("stage-2/2.5-no-midnight")
    run("psql -f start.sql")
    assert "Santiago    Sep 06 2026  Sep 06, 04:00      Sep 07, 03:00      23" in run("python days.py")
    assert [line.split()[-2:] for line in run("python report.py").splitlines()[3:]] == [["86", "0"]] * 6
    assert "Bib 9   1:45:00 or 2:45:00" in run("python solution.py")
