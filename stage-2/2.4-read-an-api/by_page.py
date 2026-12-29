"""Copy every registration, page by page. It looks fine, and it loses rows."""

import json
import os

import httpx

api = httpx.Client(
    base_url="http://localhost:8000",
    headers={"Authorization": f"Bearer {os.environ['API_KEY']}"},
    timeout=None,
)

first = api.get("/registrations", params={"page": 1}).json()
rows = first["registrations"]
for page in range(2, first["pages"] + 1):
    answer = api.get("/registrations", params={"page": page}).json()
    rows += answer.get("registrations", [])

with open("registrations.jsonl", "w") as file:
    for row in rows:
        file.write(json.dumps(row) + "\n")

print(f"Done: {len(rows)} registrations")
