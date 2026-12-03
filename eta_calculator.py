import re
from datetime import datetime, timedelta


def parse_fois_datetime(value: str):
    """Parse common FOIS time/date strings; returns None if format is unknown."""
    if not value:
        return None

    value = value.strip()
    formats = [
        "%H:%M %d-%m-%Y",
        "%H:%M %d-%m",
        "%H:%M %d/%m/%Y",
        "%d-%m-%Y %H:%M",
        "%d/%m/%Y %H:%M",
    ]

    for fmt in formats:
        try:
            parsed = datetime.strptime(value, fmt)
            if "%Y" not in fmt:
                now = datetime.now()
                parsed = parsed.replace(year=now.year)
                if parsed < now - timedelta(days=2):
                    parsed = parsed.replace(year=now.year + 1)
            return parsed
        except ValueError:
            continue

    # Extract time and day-month from longer status strings only if caller
    # passes the relevant ETA substring.
    return None


def duration_until(eta):
    if eta is None:
        return None
    delta = eta - datetime.now()
    if delta.total_seconds() < 0:
        return "ETA has passed"
    total_minutes = int(delta.total_seconds() // 60)
    days, rem = divmod(total_minutes, 1440)
    hours, minutes = divmod(rem, 60)
    return f"{days} days {hours} hours {minutes} minutes"


def compare_eta(fois_eta, scheduled_eta=None):
    """Delay can only be determined if a genuine scheduled ETA is available."""
    if fois_eta is None:
        return "FOIS ETA unavailable"
    if scheduled_eta is None:
        return "Scheduled ETA unavailable; cannot determine delay"
    difference = (fois_eta - scheduled_eta).total_seconds()
    if difference > 60:
        return "Delayed"
    if difference < -60:
        return "Early"
    return "On time"
