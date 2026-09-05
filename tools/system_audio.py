import re

from utils.logger import get_logger

logger = get_logger("jarvis.system_audio")


def _get_volume_interface():
    # pycaw newer versions return an AudioDevice wrapper that exposes EndpointVolume.
    from pycaw.pycaw import AudioUtilities

    device = AudioUtilities.GetSpeakers()
    return device.EndpointVolume


def _clamp(value, min_value=0, max_value=100):
    return max(min_value, min(max_value, value))


def volume_command(prompt):
    text = prompt.lower().strip()

    if not any(word in text for word in ["volume", "mute", "unmute"]):
        return None

    try:
        endpoint = _get_volume_interface()
    except Exception as error:
        logger.error("Volume init failed: %s", error)
        return "I could not access system volume."

    if "mute" in text and "unmute" not in text:
        try:
            endpoint.SetMute(1, None)
            return "Muted."
        except Exception:
            return "I could not mute."

    if "unmute" in text:
        try:
            endpoint.SetMute(0, None)
            return "Unmuted."
        except Exception:
            return "I could not unmute."

    match = re.search(r"(set\s+)?volume\s+(at\s+)?(\d{1,3})\s*%?$", text)
    if match:
        level = _clamp(int(match.group(3)))
        try:
            endpoint.SetMasterVolumeLevelScalar(level / 100.0, None)
            return f"Volume set to {level} percent."
        except Exception:
            return "I could not set the volume."

    if "volume up" in text or "increase volume" in text:
        try:
            current = endpoint.GetMasterVolumeLevelScalar()
            level = _clamp(int((current * 100) + 10))
            endpoint.SetMasterVolumeLevelScalar(level / 100.0, None)
            return f"Volume {level} percent."
        except Exception:
            return "I could not change the volume."

    if "volume down" in text or "decrease volume" in text:
        try:
            current = endpoint.GetMasterVolumeLevelScalar()
            level = _clamp(int((current * 100) - 10))
            endpoint.SetMasterVolumeLevelScalar(level / 100.0, None)
            return f"Volume {level} percent."
        except Exception:
            return "I could not change the volume."

    if "current volume" in text or "what is the volume" in text or "what is current volume" in text or text == "volume":
        try:
            current = int(endpoint.GetMasterVolumeLevelScalar() * 100)
            muted = endpoint.GetMute()
            if muted:
                return f"Volume is {current} percent and muted."
            return f"Volume is {current} percent."
        except Exception:
            return "I could not read the volume."

    return None
