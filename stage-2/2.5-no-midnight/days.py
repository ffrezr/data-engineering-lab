"""When does a day start, and how long does it last? It depends on the city and on the date."""

from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo


def local_day(day: date, time_zone: str) -> tuple[datetime, datetime]:
    """The instants when a local day starts and ends. Never add 24 hours to the start: ask for tomorrow."""
    zone = ZoneInfo(time_zone)
    start = datetime.combine(day, time.min, zone)
    end = datetime.combine(day + timedelta(days=1), time.min, zone)
    return start.astimezone(UTC), end.astimezone(UTC)


if __name__ == "__main__":
    print(f"{'City':<12}{'Day':<13}{'Starts (UTC)':<19}{'Ends (UTC)':<19}Hours")
    for city, zone, day in [
        ("Santiago", "America/Santiago", date(2026, 4, 4)),
        ("Santiago", "America/Santiago", date(2026, 9, 5)),
        ("Santiago", "America/Santiago", date(2026, 9, 6)),
        ("Chicago", "America/Chicago", date(2026, 11, 1)),
        ("Berlin", "Europe/Berlin", date(2026, 10, 25)),
        ("Casablanca", "Africa/Casablanca", date(2026, 9, 20)),
        ("Mumbai", "Asia/Kolkata", date(2026, 11, 15)),
        ("Tokyo", "Asia/Tokyo", date(2026, 11, 29)),
    ]:
        start, end = local_day(day, zone)
        hours = (end - start) / timedelta(hours=1)
        print(f"{city:<12}{day:%b %d %Y}  {start:%b %d, %H:%M}      {end:%b %d, %H:%M}      {hours:g}")
