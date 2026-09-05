import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from voice.text_to_speech import speak
from utils.logger import get_logger

logger = get_logger("jarvis.pim")

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(exist_ok=True)

NOTES_FILE = DATA_DIR / "notes.json"
TASKS_FILE = DATA_DIR / "tasks.json"
REMINDERS_FILE = DATA_DIR / "reminders.json"

IST = timezone(timedelta(hours=5, minutes=30))


def _load_json(path, default):
    if not path.exists():
        _save_json(path, default)
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def add_note(prompt):
    text = prompt.strip()
    lower = text.lower()

    if not (
        lower.startswith("note ")
        or lower.startswith("take a note ")
        or "note that" in lower
        or lower.startswith("please note")
    ):
        return None

    if lower.startswith("note "):
        content = text.split(" ", 1)[1].strip()
    elif lower.startswith("take a note "):
        content = text[len("take a note ") :].strip()
    elif "note that" in lower:
        content = text.lower().split("note that", 1)[1].strip()
    else:
        content = text.lower().replace("please note", "", 1).strip()

    if not content:
        return "What should I note?"

    notes = _load_json(NOTES_FILE, [])
    notes.append({"text": content, "ts": datetime.now(IST).isoformat()})
    _save_json(NOTES_FILE, notes[-200:])
    return "Noted."


def list_notes(prompt):
    lower = prompt.lower().strip()

    if lower in ["show notes", "my notes", "list notes", "notes"]:
        pass
    elif "notes" in lower and ("show" in lower or "list" in lower or "my" in lower):
        pass
    else:
        return None

    notes = _load_json(NOTES_FILE, [])

    if not notes:
        return "You have no notes."

    last = notes[-5:]
    return "Recent notes: " + " | ".join(n["text"] for n in last)


def add_task(prompt):
    text = prompt.strip()
    lower = text.lower()

    if not (lower.startswith("todo ") or lower.startswith("to do ") or lower.startswith("add task ")):
        return None

    content = text.split(" ", 1)[1].strip()

    if not content:
        return "What task should I add?"

    tasks = _load_json(TASKS_FILE, [])
    tasks.append({"text": content, "done": False, "ts": datetime.now(IST).isoformat()})
    _save_json(TASKS_FILE, tasks[-200:])
    return "Task added."


def list_tasks(prompt):
    lower = prompt.lower().strip()

    if lower in ["show tasks", "my tasks", "list tasks", "tasks", "todo list"]:
        pass
    elif "tasks" in lower and ("show" in lower or "list" in lower or "my" in lower):
        pass
    elif "todo" in lower and ("show" in lower or "list" in lower or "my" in lower):
        pass
    else:
        return None

    tasks = _load_json(TASKS_FILE, [])
    pending = [t for t in tasks if not t.get("done")]

    if not pending:
        return "No pending tasks."

    pending = pending[-5:]
    return "Pending tasks: " + " | ".join(t["text"] for t in pending)


def complete_task(prompt):
    lower = prompt.lower().strip()

    if not (lower.startswith("done ") or lower.startswith("complete task ")):
        return None

    text = prompt.split(" ", 1)[1].strip()

    if not text:
        return "Tell me which task to complete."

    tasks = _load_json(TASKS_FILE, [])
    for task in reversed(tasks):
        if not task.get("done") and text.lower() in task.get("text", "").lower():
            task["done"] = True
            _save_json(TASKS_FILE, tasks)
            return "Marked as done."

    return "I could not find that task."


@dataclass
class Reminder:
    due_ts: str
    text: str
    fired: bool = False


def _parse_in_time(lower):
    match = re.search(r"remind me in (\d+)\s*(second|seconds|minute|minutes|hour|hours)\b", lower)
    if not match:
        return None
    amount = int(match.group(1))
    unit = match.group(2)
    delta = None
    if "second" in unit:
        delta = timedelta(seconds=amount)
    elif "minute" in unit:
        delta = timedelta(minutes=amount)
    elif "hour" in unit:
        delta = timedelta(hours=amount)
    return datetime.now(IST) + delta


def _parse_at_time(lower):
    match = re.search(r"remind me at (\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b", lower)
    if not match:
        return None
    hour = int(match.group(1))
    minute = int(match.group(2) or "0")
    ampm = match.group(3)

    if ampm:
        if ampm == "pm" and hour != 12:
            hour += 12
        if ampm == "am" and hour == 12:
            hour = 0

    now = datetime.now(IST)
    due = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if due < now:
        due = due + timedelta(days=1)
    return due


def add_reminder(prompt):
    lower = prompt.lower().strip()

    if not lower.startswith("remind me"):
        return None

    due = _parse_in_time(lower) or _parse_at_time(lower)

    if not due:
        return "Try: 'remind me in 10 minutes to drink water' or 'remind me at 7:30 pm to study'."

    text = prompt
    for prefix in ["remind me in", "remind me at", "remind me"]:
        if prefix in lower:
            # Keep original text but remove leading "remind me ..."
            break

    # Extract message after "to" if present.
    message = None
    m = re.search(r"\bto\b(.*)$", prompt, flags=re.IGNORECASE)
    if m:
        message = m.group(1).strip()
    else:
        message = "Reminder"

    reminders = _load_json(REMINDERS_FILE, [])
    reminders.append({"due_ts": due.isoformat(), "text": message, "fired": False})
    _save_json(REMINDERS_FILE, reminders[-200:])
    return f"Okay. I will remind you at {due.strftime('%I:%M %p')}."


def list_reminders(prompt):
    lower = prompt.lower().strip()

    if lower in ["show reminders", "my reminders", "list reminders", "reminders"]:
        pass
    elif "reminders" in lower and ("show" in lower or "list" in lower or "my" in lower):
        pass
    else:
        return None

    reminders = _load_json(REMINDERS_FILE, [])
    pending = [r for r in reminders if not r.get("fired")]

    if not pending:
        return "No pending reminders."

    pending = sorted(pending, key=lambda r: r.get("due_ts", ""))[:5]
    parts = []
    for r in pending:
        try:
            due = datetime.fromisoformat(r["due_ts"])
            parts.append(f"{due.strftime('%I:%M %p')}: {r['text']}")
        except Exception:
            parts.append(r.get("text", "Reminder"))
    return "Upcoming: " + " | ".join(parts)


def reminder_tick():
    reminders = _load_json(REMINDERS_FILE, [])
    changed = False
    now = datetime.now(IST)

    for r in reminders:
        if r.get("fired"):
            continue
        try:
            due = datetime.fromisoformat(r["due_ts"])
        except Exception:
            continue
        if due <= now:
            r["fired"] = True
            changed = True
            text = r.get("text") or "Reminder"
            logger.info("Reminder fired: %s", text)
            speak(f"Reminder: {text}")

    if changed:
        _save_json(REMINDERS_FILE, reminders)
