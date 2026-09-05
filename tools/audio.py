import sounddevice as sd

from memory.memory import get_setting, set_setting


def list_microphones(prompt):
    text = prompt.lower().strip()

    if text not in ["list microphones", "microphones", "list mic", "list mics"]:
        return None

    devices = sd.query_devices()
    lines = []
    for index, device in enumerate(devices):
        if device.get("max_input_channels", 0) > 0:
            lines.append(f"{index}: {device.get('name')}")

    return "Microphones: " + " | ".join(lines[:10])


def set_microphone(prompt):
    text = prompt.lower().strip()

    if not text.startswith("set microphone"):
        return None

    parts = text.split()
    number = None
    for part in parts:
        if part.isdigit():
            number = int(part)
            break

    if number is None:
        return "Say: set microphone 1"

    set_setting("mic_device", number)
    return f"Microphone set to device {number}."


def get_mic_device():
    return get_setting("mic_device", None)

