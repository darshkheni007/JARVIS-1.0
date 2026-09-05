import json
from pathlib import Path
from datetime import datetime, timedelta, timezone

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(exist_ok=True)
PENDING_FILE = DATA_DIR / "pending_action.json"

IST = timezone(timedelta(hours=5, minutes=30))


def set_pending(action_type, payload, ttl_seconds=30):
    data = {
        "type": action_type,
        "payload": payload,
        "expires_at": (datetime.now(IST) + timedelta(seconds=ttl_seconds)).isoformat(),
    }
    PENDING_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def clear_pending():
    try:
        if PENDING_FILE.exists():
            PENDING_FILE.unlink()
    except Exception:
        pass


def get_pending():
    if not PENDING_FILE.exists():
        return None
    try:
        data = json.loads(PENDING_FILE.read_text(encoding="utf-8"))
    except Exception:
        return None

    expires_at = data.get("expires_at")
    if not expires_at:
        return None

    try:
        exp = datetime.fromisoformat(expires_at)
    except Exception:
        return None

    if exp < datetime.now(IST):
        clear_pending()
        return None

    return data

