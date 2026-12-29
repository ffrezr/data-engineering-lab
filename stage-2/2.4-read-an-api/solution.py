"""The exercise of post 2.4: read by page number, but asking again when the API fails.

No page gets lost now, and rows still do, because the list moves while we read it.
"""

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
    for attempt in range(1, ATTEMPTS + 1):
        wait = 2 ** (attempt - 1) * random.uniform(0.5, 1)
        try:
            response = api.get(path, params=params)
            if response.status_code not in WORTH_ANOTHER_TRY:
                return response.raise_for_status().json()
            wait = float(response.headers.get("Retry-After", wait))
        except httpx.TransportError:
            pass
        time.sleep(wait)
    raise SystemExit(f"No answer after {ATTEMPTS} attempts")


page, pages, rows = 1, 1, []
while page <= pages:
    answer = get("/registrations", page=page)
    rows, pages, page = rows + answer["registrations"], answer["pages"], page + 1

with open("registrations.jsonl", "w") as file:
    for row in rows:
        file.write(json.dumps(row) + "\n")

print(f"Done: {len(rows)} registrations")
