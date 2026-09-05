import json
from pathlib import Path

from memory.memory import DEFAULT_MEMORY, load_memory, save_memory, set_setting

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
NOTES_FILE = DATA_DIR / "notes.json"
TASKS_FILE = DATA_DIR / "tasks.json"
REMINDERS_FILE = DATA_DIR / "reminders.json"
CAL_FILE = DATA_DIR / "calendar.ics"
SEARCH_CACHE = DATA_DIR / "last_search.json"
PENDING_ACTION = DATA_DIR / "pending_action.json"


def clear_history(prompt):
    text = prompt.lower().strip()
    if text not in ["clear history", "clear my history", "delete history", "reset memory"]:
        return None

    data = load_memory()
    data["conversation_history"] = []
    save_memory(data)
    return "History cleared."


def dont_log(prompt):
    text = prompt.lower().strip()
    if text not in ["dont log", "don't log", "stop logging", "privacy mode on"]:
        return None

    set_setting("log_enabled", False)
    return "Logging disabled."


def do_log(prompt):
    text = prompt.lower().strip()
    if text not in ["start logging", "logging on", "privacy mode off"]:
        return None

    set_setting("log_enabled", True)
    return "Logging enabled."


def forget_everything(prompt):
    text = prompt.lower().strip()
    triggers = [
        "forget everything",
        "forget all",
        "forget all things",
        "forget all data",
        "forget all history",
        "delete all data",
        "clear everything",
        "wipe data",
    ]

    if not any(t in text for t in triggers):
        return None

    # Reset memory file (history + facts + settings back to defaults).
    save_memory(json.loads(json.dumps(DEFAULT_MEMORY)))

    # Remove other local data files.
    for path in [NOTES_FILE, TASKS_FILE, REMINDERS_FILE, CAL_FILE, SEARCH_CACHE, PENDING_ACTION]:
        try:
            if path.exists():
                path.unlink()
        except Exception:
            pass

    return "Done. I forgot everything stored locally (history, facts, notes, tasks, reminders, calendar, and recent search cache)."
