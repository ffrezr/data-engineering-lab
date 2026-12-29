"""Copy every registration, always asking for the ones after the last that arrived."""

import json
import os
import random
import time

import httpx

ATTEMPTS = 5
WORTH_ANOTHER_TRY = {429, 500, 502, 503, 504}

api = httpx.Client(
    base_url="http://localhost:8000",
    headers={"Authorization": f"Bearer {os.environ['API_KEY']}"},
    timeout=5,
)


def get(path, **params):
    """Ask until the API answers. If it doesn't, stop with an error: half a copy is worse than none."""
    for attempt in range(1, ATTEMPTS + 1):
        wait = 2 ** (attempt - 1) * random.uniform(0.5, 1)
        try:
            response = api.get(path, params=params)
            if response.status_code not in WORTH_ANOTHER_TRY:
                return response.raise_for_status().json()
            problem = response.status_code
            wait = float(response.headers.get("Retry-After", wait))
        except httpx.TransportError as error:
            problem = type(error).__name__
        print(f"  {problem} after id {params['after']}. Attempt {attempt} of {ATTEMPTS}, next one in {wait:.1f} s")
        time.sleep(wait)
    raise SystemExit(f"No answer after {ATTEMPTS} attempts")


last_id, total = 0, 0
with open("registrations.jsonl", "w") as file:
    while rows := get("/registrations", after=last_id)["registrations"]:
        for row in rows:
            file.write(json.dumps(row) + "\n")
        last_id, total = rows[-1]["id"], total + len(rows)

print(f"Done: {total} registrations")
