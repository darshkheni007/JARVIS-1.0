import pyttsx3

from memory.memory import set_setting


def list_voices(prompt):
    text = prompt.lower().strip()
    if text not in ["list voices", "voices", "tts voices", "list tts voices"]:
        return None

    engine = pyttsx3.init()
    voices = engine.getProperty("voices") or []
    parts = []
    for idx, v in enumerate(voices[:12]):
        name = getattr(v, "name", "voice")
        vid = getattr(v, "id", "")
        parts.append(f"{idx}: {name} ({vid})")
    try:
        engine.stop()
    except Exception:
        pass

    if not parts:
        return "No TTS voices found."
    return "Voices: " + " | ".join(parts)


def set_voice_rate(prompt):
    lower = prompt.lower().strip()
    if not lower.startswith("set voice rate"):
        return None

    parts = lower.split()
    number = None
    for p in parts:
        if p.isdigit():
            number = int(p)
            break

    if number is None:
        return "Say: set voice rate 220"

    set_setting("voice_rate", number)
    return f"Voice rate set to {number}."

