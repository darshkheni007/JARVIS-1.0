import re

import screen_brightness_control as sbc

from utils.logger import get_logger

logger = get_logger("jarvis.brightness")


def _clamp(value, min_value=0, max_value=100):
    return max(min_value, min(max_value, value))


def brightness_command(prompt):
    text = prompt.lower().strip()

    if "brightness" not in text:
        return None

    # Setting brightness should not require reading brightness first (WMI can be blocked).
    match = re.search(r"(set\s+)?brightness\s+(at\s+)?(\d{1,3})\s*%?$", text)
    if match:
        value = _clamp(int(match.group(3)))
        try:
            sbc.set_brightness(value)
            return f"Brightness set to {value} percent."
        except Exception as error:
            logger.error("Brightness set failed: %s", error)
            return "I could not set brightness (it may be blocked on this device)."

    try:
        current = sbc.get_brightness()
        current_value = current[0] if isinstance(current, list) and current else int(current)
    except Exception as error:
        logger.error("Brightness read failed: %s", error)
        message = str(error).lower()
        if "access denied" in message or "generator didn't stop after throw" in message:
            return "Brightness control is blocked by Windows permissions on this device. Try running PowerShell as Administrator, or use your laptop brightness keys."
        return "I could not access brightness on this device."

    if "brightness up" in text or "increase brightness" in text:
        value = _clamp(current_value + 10)
        try:
            sbc.set_brightness(value)
            return f"Brightness {value} percent."
        except Exception:
            return "I could not change brightness."

    if "brightness down" in text or "decrease brightness" in text:
        value = _clamp(current_value - 10)
        try:
            sbc.set_brightness(value)
            return f"Brightness {value} percent."
        except Exception:
            return "I could not change brightness."

    if text in ["brightness", "current brightness", "what is the brightness"]:
        return f"Brightness is {current_value} percent."

    return None
