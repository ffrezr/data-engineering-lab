"""Compare the copy with what the API has now."""

import json
import os

import httpx

headers = {"Authorization": f"Bearer {os.environ['API_KEY']}"}
in_api = set(httpx.get("http://localhost:8000/registrations/ids", headers=headers).json())

with open("registrations.jsonl") as file:
    copied = [json.loads(line)["id"] for line in file]

print(f"The API has {len(in_api)} registrations, and the copy has {len(copied)} rows")
print(f"  Repeated in the copy:   {len(copied) - len(set(copied))}")
print(f"  Missing from the copy:  {len(in_api - set(copied))}")
print(f"  Cancelled since then:   {len(set(copied) - in_api)}")
