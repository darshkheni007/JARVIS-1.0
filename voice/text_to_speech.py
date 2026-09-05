import threading

import pyttsx3

from memory.memory import get_setting

DEFAULT_RATE = 235
DEFAULT_VOLUME = 1.0

_lock = threading.Lock()
_current_engine = None


def clean_for_speech(text):
    if not text:
        return ""

    replacements = {
        "**": "",
        "*": "",
        "#": "",
        "`": "",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return " ".join(text.split()).strip()


def stop_speaking():
    with _lock:
        global _current_engine
        if _current_engine is None:
            return
        try:
            _current_engine.stop()
        except Exception:
            pass


def speak(text):
    text = clean_for_speech(text)
    if not text:
        return

    # Recreate engine per utterance for reliability on Windows SAPI.
    # We keep a reference so stop_speaking() can interrupt.
    engine = None
    try:
        with _lock:
            global _current_engine
            engine = pyttsx3.init()
            _current_engine = engine

            rate = int(get_setting("voice_rate", DEFAULT_RATE) or DEFAULT_RATE)
            engine.setProperty("rate", rate)
            engine.setProperty("volume", DEFAULT_VOLUME)

        engine.say(text)
        engine.runAndWait()
    except Exception:
        pass
    finally:
        with _lock:
            if _current_engine is engine:
                _current_engine = None
        try:
            if engine is not None:
                engine.stop()
        except Exception:
            pass
