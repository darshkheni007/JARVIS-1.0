import re
import subprocess
from urllib.parse import quote_plus

from memory.memory import recall_fact


def _adb_cmd(args, timeout=8):
    # Returns (ok, stdout_or_error)
    try:
        result = subprocess.run(
            ["adb", *args],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError:
        return False, "ADB is not installed or not on PATH."
    except Exception as error:
        return False, str(error)

    out = (result.stdout or "").strip()
    err = (result.stderr or "").strip()

    if result.returncode != 0:
        return False, err or out or f"adb failed ({result.returncode})"

    return True, out or err or ""


def _ensure_device():
    ok, out = _adb_cmd(["devices"])
    if not ok:
        return False, out

    lines = [l.strip() for l in out.splitlines() if l.strip()]
    devices = [l for l in lines[1:] if "\tdevice" in l]
    if not devices:
        return False, (
            "No Android device detected. Connect your phone with USB debugging enabled, "
            "then run: adb devices"
        )

    return True, ""


def _normalize_phone(phone):
    digits = re.sub(r"[^\d+]", "", phone)
    if digits.startswith("00"):
        digits = "+" + digits[2:]
    return digits


def _lookup_contact(name):
    raw = name.lower().strip()
    raw = re.sub(r"[^\w\s]", "", raw)
    raw = " ".join(raw.split())

    phone = recall_fact(f"contact:{raw}")
    if phone:
        phone = phone.strip()
        if phone:
            return _normalize_phone(phone)

    # Fuzzy fallback: try matching stored contacts by substring.
    try:
        from memory.memory import load_memory

        facts = load_memory().get("facts", {})
        candidates = []
        for key, value in facts.items():
            if not key.startswith("contact:"):
                continue
            contact_name = key.replace("contact:", "", 1).strip().lower()
            if not value:
                continue
            if raw == contact_name or raw in contact_name or contact_name in raw:
                candidates.append((contact_name, value))
        if candidates:
            # Take shortest name match.
            candidates.sort(key=lambda x: len(x[0]))
            return _normalize_phone(candidates[0][1])
    except Exception:
        pass

    return None


def call_contact(prompt):
    text = prompt.strip()
    lower = text.lower().strip()

    # call dk / dial dk / call +919...
    if not (lower.startswith("call ") or lower.startswith("dial ")):
        return None

    who = lower.split(" ", 1)[1].strip()
    phone = _lookup_contact(who) if not re.search(r"\d", who) else _normalize_phone(who)
    if not phone:
        return "I do not know that contact. Say: remember contact DK is +91XXXXXXXXXX"

    ok, msg = _ensure_device()
    if not ok:
        return msg + " (Install Android Platform Tools and enable USB debugging.)"

    # ACTION_DIAL (does not place call automatically; safer)
    ok, out = _adb_cmd(["shell", "am", "start", "-a", "android.intent.action.DIAL", "-d", f"tel:{phone}"])
    if not ok:
        return f"I could not open the dialer: {out}"
    return "Opened dialer on your phone."


def sms_contact(prompt):
    text = prompt.strip()
    lower = text.lower().strip()

    # sms dk hi / text dk hi / message dk hi
    m = re.match(r"^(sms|text|message)\s+(.+?)\s+(.+)$", lower)
    if not m:
        return None

    who = m.group(2).strip()
    message = text.split(None, 2)[2].strip()
    phone = _lookup_contact(who) if not re.search(r"\d", who) else _normalize_phone(who)
    if not phone:
        return "I do not know that contact. Say: remember contact DK is +91XXXXXXXXXX"

    ok, msg = _ensure_device()
    if not ok:
        return msg + " (Install Android Platform Tools and enable USB debugging.)"

    # ACTION_SENDTO with sms: uri; extras for body
    ok, out = _adb_cmd(
        [
            "shell",
            "am",
            "start",
            "-a",
            "android.intent.action.SENDTO",
            "-d",
            f"sms:{phone}",
            "--es",
            "sms_body",
            message,
        ]
    )
    if not ok:
        return f"I could not open SMS composer: {out}"
    return "Opened SMS draft on your phone. Tap send to send it."


def whatsapp_message_contact(prompt):
    text = prompt.strip()
    lower = text.lower().strip()

    # whatsapp message dk hi
    m = re.match(r"^whatsapp\s+message\s+(.+?)\s+(.+)$", lower)
    if not m:
        return None

    who = m.group(1).strip()
    message = text.split(None, 2)[2].strip()
    phone = _lookup_contact(who) if not re.search(r"\d", who) else _normalize_phone(who)
    if not phone:
        return "I do not know that contact. Say: remember contact DK is +91XXXXXXXXXX"

    ok, msg = _ensure_device()
    if not ok:
        return msg + " (Install Android Platform Tools and enable USB debugging.)"

    # Use wa.me deep link; opens WhatsApp chat with message filled (user taps send).
    url = f"https://wa.me/{phone.lstrip('+')}?text={quote_plus(message)}"
    ok, out = _adb_cmd(["shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", url])
    if not ok:
        return f"I could not open WhatsApp: {out}"
    return "Opened WhatsApp message draft on your phone. Tap send to send it."


def whatsapp_call_contact(prompt):
    lower = prompt.lower().strip()
    if not lower.startswith("whatsapp call "):
        return None

    who = lower.replace("whatsapp call", "", 1).strip()
    phone = _lookup_contact(who) if not re.search(r"\d", who) else _normalize_phone(who)
    if not phone:
        return "I do not know that contact. Say: remember contact DK is +91XXXXXXXXXX"

    ok, msg = _ensure_device()
    if not ok:
        return msg + " (Install Android Platform Tools and enable USB debugging.)"

    # WhatsApp call intents are not officially stable. Best-effort: open chat; user taps call.
    url = f"https://wa.me/{phone.lstrip('+')}"
    ok, out = _adb_cmd(["shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", url])
    if not ok:
        return f"I could not open WhatsApp: {out}"
    return "Opened WhatsApp chat on your phone. Tap the call button to call."
