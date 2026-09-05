import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from icalendar import Calendar, Event

from utils.logger import get_logger

logger = get_logger("jarvis.calendar")

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(exist_ok=True)
CAL_FILE = DATA_DIR / "calendar.ics"

IST = timezone(timedelta(hours=5, minutes=30))


def _load_calendar():
    if not CAL_FILE.exists():
        cal = Calendar()
        cal.add("prodid", "-//Jarvis Local Calendar//")
        cal.add("version", "2.0")
        CAL_FILE.write_bytes(cal.to_ical())
        return cal

    try:
        return Calendar.from_ical(CAL_FILE.read_bytes())
    except Exception:
        cal = Calendar()
        cal.add("prodid", "-//Jarvis Local Calendar//")
        cal.add("version", "2.0")
        return cal


def _save_calendar(cal):
    CAL_FILE.write_bytes(cal.to_ical())


def add_event(prompt):
    text = prompt.strip()
    lower = text.lower()

    if not (lower.startswith("add event ") or " event " in lower):
        return None

    # Format: add event <title> on YYYY-MM-DD at HH:MM
    match = re.search(r"add event (.+?) on (\d{4}-\d{2}-\d{2}) at (\d{1,2})(?::(\d{2}))?\b", lower)
    if match:
        title = match.group(1).strip()
        date_str = match.group(2)
        hour = int(match.group(3))
        minute = int(match.group(4) or "0")

        try:
            start = datetime.fromisoformat(date_str).replace(hour=hour, minute=minute, tzinfo=IST)
        except Exception:
            return "Invalid date/time."
    else:
        # Format: event <title> today at HH:MM (spoken-friendly)
        match2 = re.search(r"event (.+?) (today|tonight) at (\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b", lower)
        if not match2:
            return None
        title = match2.group(1).strip()
        hour = int(match2.group(3))
        minute = int(match2.group(4) or "0")
        ampm = match2.group(5)
        if ampm:
            if ampm == "pm" and hour != 12:
                hour += 12
            if ampm == "am" and hour == 12:
                hour = 0
        now = datetime.now(IST)
        start = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if start < now:
            start = start + timedelta(days=1)

    end = start + timedelta(minutes=30)

    cal = _load_calendar()
    event = Event()
    event.add("summary", title)
    event.add("dtstart", start)
    event.add("dtend", end)
    event.add("dtstamp", datetime.now(IST))
    cal.add_component(event)
    _save_calendar(cal)

    return f"Event added: {title} at {start.strftime('%I:%M %p')} on {start.strftime('%Y-%m-%d')}."


def todays_events(prompt):
    lower = prompt.lower().strip()
    if lower in ["today events", "show today events", "calendar today", "today calendar"]:
        pass
    elif "today" in lower and ("event" in lower or "events" in lower):
        pass
    else:
        return None

    cal = _load_calendar()
    now = datetime.now(IST)
    day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    day_end = day_start + timedelta(days=1)

    events = []
    for component in cal.walk():
        if component.name != "VEVENT":
            continue
        dtstart = component.get("dtstart")
        summary = component.get("summary")
        if not dtstart or not summary:
            continue
        try:
            start = dtstart.dt
            if start.tzinfo is None:
                start = start.replace(tzinfo=IST)
        except Exception:
            continue
        if day_start <= start < day_end:
            events.append((start, str(summary)))

    if not events:
        return "No events today."

    events.sort(key=lambda x: x[0])
    parts = [f"{t.strftime('%I:%M %p')}: {s}" for t, s in events[:5]]
    return "Today: " + " | ".join(parts)
