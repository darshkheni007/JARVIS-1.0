import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
MEMORY_FILE = DATA_DIR / "memory.json"

DEFAULT_MEMORY = {
    "conversation_history": [],
    "facts": {},
    "settings": {
        "language": "English",
        "voice_rate": 235,
        "personality": "jarvis",
        "log_enabled": True,
    },
}


def ensure_data_dir():
    DATA_DIR.mkdir(exist_ok=True)


def load_memory():
    ensure_data_dir()

    if not MEMORY_FILE.exists():
        save_memory(DEFAULT_MEMORY)
        return DEFAULT_MEMORY.copy()

    try:
        with MEMORY_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError):
        data = DEFAULT_MEMORY.copy()

    for key, value in DEFAULT_MEMORY.items():
        data.setdefault(key, value.copy() if isinstance(value, dict) else value)

    return data


def save_memory(data):
    ensure_data_dir()

    with MEMORY_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def add_to_memory(user, ai):
    data = load_memory()
    if not data.get("settings", {}).get("log_enabled", True):
        return
    history = data.setdefault("conversation_history", [])
    history.append({"user": user, "ai": ai})
    data["conversation_history"] = history[-30:]
    save_memory(data)


def get_memory(limit=5):
    data = load_memory()
    history = ""

    for item in data.get("conversation_history", [])[-limit:]:
        history += f"User: {item['user']}\nJarvis: {item['ai']}\n"

    facts = data.get("facts", {})

    if facts:
        history += "\nKnown facts:\n"
        for key, value in facts.items():
            history += f"- {key}: {value}\n"

    return history


def remember_fact(key, value):
    data = load_memory()
    facts = data.setdefault("facts", {})
    facts[key.strip().lower()] = value.strip()
    save_memory(data)


def recall_fact(key):
    data = load_memory()
    return data.get("facts", {}).get(key.strip().lower())


def get_setting(name, default=None):
    data = load_memory()
    return data.get("settings", {}).get(name, default)


def set_setting(name, value):
    data = load_memory()
    settings = data.setdefault("settings", {})
    settings[name] = value
    save_memory(data)


def get_all_settings():
    return load_memory().get("settings", {}).copy()
