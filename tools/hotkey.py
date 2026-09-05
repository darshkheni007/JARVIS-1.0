from memory.memory import get_setting, set_setting


def enable_hotkey(prompt):
    text = prompt.lower().strip()

    if text not in ["enable hotkey", "turn on hotkey", "hotkey on"]:
        return None

    set_setting("hotkey_enabled", True)
    return "Hotkey enabled. Use Ctrl+Space to wake Jarvis."


def disable_hotkey(prompt):
    text = prompt.lower().strip()

    if text not in ["disable hotkey", "turn off hotkey", "hotkey off"]:
        return None

    set_setting("hotkey_enabled", False)
    return "Hotkey disabled."


def is_hotkey_enabled():
    return bool(get_setting("hotkey_enabled", False))

