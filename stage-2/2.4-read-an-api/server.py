"""The registrations API of an invented partner, on a bad day.

    python server.py

It serves a thousand registrations and fails on purpose. It fails in the same way for everyone,
because the day starts over each time that a client asks for the first page.
"""

import os
import random
import time

import uvicorn
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPBearer

from lab.world import FIRST_NAMES, LAST_NAMES, RACES

PAGE = 100


class Day:
    """The registrations, and how many requests the API has answered today."""

    def __init__(self):
        dice = random.Random("partner")
        self.requests = 0
        self.registrations = [
            {
                "id": number,
                "runner": f"{dice.choice(FIRST_NAMES)} {dice.choice(LAST_NAMES)}",
                "race": dice.choice(RACES).name,
            }
            for number in range(1, 1001)
        ]

    def next_request(self):
        self.requests += 1
        if self.requests == 3:  # Someone cancels
            self.registrations = [row for row in self.registrations if row["id"] != 950]
        if self.requests == 6:  # Three people sign up
            for number in (1001, 1002, 1003):
                self.registrations.append({"id": number, "runner": "Maya Soto", "race": RACES[number % 6].name})

        if self.requests == 4:
            raise HTTPException(500, "Something went wrong")
        if self.requests == 7:
            raise HTTPException(429, "Too many requests", headers={"Retry-After": "2"})
        if self.requests == 9:
            time.sleep(8)


day = Day()


def check_key(credentials=Depends(HTTPBearer())):
    if credentials.credentials != os.environ["API_KEY"]:
        raise HTTPException(401, "Wrong key")


app = FastAPI(dependencies=[Depends(check_key)])


@app.get("/registrations")
def list_registrations(page: int | None = None, after: int | None = None):
    """Two ways to read the list: by page number, newest first, or after an id, oldest first."""
    global day
    if page == 1 or after == 0:
        day = Day()
    day.next_request()

    if after is not None:
        rows = [row for row in day.registrations if row["id"] > after][:PAGE]
        return {"registrations": rows}

    newest_first = day.registrations[::-1]
    pages = -(-len(newest_first) // PAGE)
    return {"registrations": newest_first[(page - 1) * PAGE : page * PAGE], "pages": pages}


@app.get("/registrations/ids")
def list_ids():
    """The truth, to check a copy. A real API gives you a count at most."""
    return [row["id"] for row in day.registrations]


if __name__ == "__main__":
    uvicorn.run(app, port=8000)
