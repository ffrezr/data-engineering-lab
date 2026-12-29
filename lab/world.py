"""The race company: an invented business that organizes and times running races.

The six races, the runners, and the results don't exist. The cities do, and so do their time
zones, because half of the problems in this lab come from there.
"""

from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo


@dataclass(frozen=True)
class Race:
    race_id: int
    name: str
    city: str
    country: str
    time_zone: str
    local_start: str  # what the clock on the wall says
    distance_m: int
    currency: str
    fee: int

    @property
    def starts_at(self) -> datetime:
        return datetime.fromisoformat(self.local_start).replace(tzinfo=ZoneInfo(self.time_zone))


RACES = [
    Race(1, "Santiago Lantern 10K", "Santiago", "CL", "America/Santiago", "2026-09-05 23:00", 10_000, "CLP", 25_000),
    Race(2, "Casablanca Lighthouse Half", "Casablanca", "MA", "Africa/Casablanca", "2026-10-04 08:00", 21_097, "MAD", 350),
    Race(3, "Chicago Switchyard 10 Miler", "Chicago", "US", "America/Chicago", "2026-10-18 07:30", 16_093, "USD", 75),
    Race(4, "Berlin Night Owl Half", "Berlin", "DE", "Europe/Berlin", "2026-10-25 00:30", 21_097, "EUR", 55),
    Race(5, "Mumbai First Light 10K", "Mumbai", "IN", "Asia/Kolkata", "2026-11-15 06:00", 10_000, "INR", 1_200),
    Race(6, "Tokyo Paper Crane Marathon", "Tokyo", "JP", "Asia/Tokyo", "2026-11-29 09:00", 42_195, "JPY", 16_000),
]

FIRST_NAMES = (
    "Aiko Amina Ana Anjali Arjun Camila Carlos Clara David Diego Emi Emily Emma Fatima Felix Hana Hugo Ines "
    "Isha James Jonas Karim Kenji Lena Leila Lucas Maria Mateo Maya Mehdi Mia Naoki Nadia Noah Omar Paula "
    "Priya Rahul Rania Riya Sofia Sven Takumi Tomas Valentina Vikram Yui Yusuf Zoe Youssef"
).split()

LAST_NAMES = (
    "Alami Becker Bennani Brown Castro Clark Das Diaz Fernandez Fischer Fuentes Garcia Hayashi Idrissi Ito "
    "Iyer Johnson Kato Khan Klein Kobayashi Lopez Mehta Miller Mori Morales Muller Nair Patel Perez Reddy "
    "Reyes Rojas Sato Schmidt Shah Silva Soto Suzuki Tanaka Taylor Tazi Torres Wagner Walker Weber Wilson "
    "Yamada Young Ziani"
).split()

CLUBS = ["Tortuga Club", "Last Train Runners", "Kilometer Null", "Second Breakfast RC", "Long Way Home", "Rice Ball Runners"]
