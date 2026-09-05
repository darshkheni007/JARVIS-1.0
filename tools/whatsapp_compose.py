import re
from urllib.parse import quote_plus
import webbrowser

from memory.memory import recall_fact, remember_fact


def _normalize_phone(phone):
    digits = re.sub(r"[^\d+]", "", phone)
    if digits.startswith("00"):
        digits = "+" + digits[2:]
    return digits


def remember_contact(prompt):
    text = prompt.strip()
    lower = text.lower()

    if not lower.startswith("remember contact "):
        return None

    # remember contact dk is +91xxxxxxxxxx
    rest = text[len("remember contact ") :].strip()

    # Allow: "remember contact is DK is +91..." (speech often inserts extra "is")
    if rest.lower().startswith("is "):
        rest = rest[3:].strip()

    if " is " not in rest:
        return "Use: remember contact <name> is <phone>"

    name, phone = rest.split(" is ", 1)
    name = name.strip().lower()
    phone = _normalize_phone(phone.strip())

    if not name or not phone:
        return "Use: remember contact <name> is <phone>"

    remember_fact(f"contact:{name}", phone)
    return f"Saved contact {name}."


def whatsapp_compose(prompt):
    lower = prompt.lower().strip()

    # Examples:
    # whatsapp message dk hi
    # compose whatsapp to dk hi
    # send whatsapp to dk hi  (compose only; user presses send)
    patterns = [
        r"^whatsapp message to (.+?) (.+)$",
        r"^whatsapp message (.+?) (.+)$",
        r"^compose whatsapp to (.+?) (.+)$",
        r"^send whatsapp to (.+?) (.+)$",
    ]

    match = None
    for pat in patterns:
        match = re.match(pat, lower)
        if match:
            break

    if not match:
        return None

    who = match.group(1).strip().lower()
    message = prompt.strip()

    # Re-extract message from original prompt after the name token to preserve casing.
    # Best-effort: split on who once.
    parts = re.split(re.escape(who), prompt, flags=re.IGNORECASE, maxsplit=1)
    if len(parts) == 2:
        after = parts[1].strip()
        # Remove leading "to" if present.
        after = re.sub(r"^to\s+", "", after, flags=re.IGNORECASE).strip()
        if after:
            message = after

    phone = recall_fact(f"contact:{who}")

    if not phone:
        return "I do not know that contact. Say: remember contact DK is +91XXXXXXXXXX"

    phone = _normalize_phone(phone)

    # Use wa.me (works in browser and usually hands off to WhatsApp Desktop/Web).
    url = f"https://wa.me/{phone.lstrip('+')}?text={quote_plus(message)}"
    webbrowser.open(url)
    return "Opened a WhatsApp message draft. Please press Send in WhatsApp."
