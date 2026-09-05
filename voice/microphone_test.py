import sys
import time
from pathlib import Path

import numpy as np
import sounddevice as sd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from voice.speech_to_text import listen


def show_devices():
    print("🎙️ Available audio devices:")
    print(sd.query_devices())
    print()
    print("🎯 Default device:")
    print(sd.default.device)


def test_volume(duration=5, samplerate=16000):
    print()
    print("🎚️ Speak now. Testing microphone volume for 5 seconds...")

    recording = sd.rec(
        int(duration * samplerate),
        samplerate=samplerate,
        channels=1,
        dtype="int16",
    )
    sd.wait()

    level = np.sqrt(np.mean(recording.astype("float32") ** 2)) / 32768.0
    peak = np.max(np.abs(recording.astype("float32"))) / 32768.0

    print(f"🎚️ Average mic level: {level:.4f}")
    print(f"🔊 Peak mic level: {peak:.4f}")

    if peak < 0.005:
        print("❌ Mic input is too low or the wrong microphone is selected.")
    else:
        print("✅ Microphone is receiving sound.")


def test_recognition():
    print()
    print("🗣️ Say a short sentence like: hello jarvis")
    print("⏳ Recording starts in 2 seconds...")
    time.sleep(2)
    print("🎙️ Speak now...")
    text = listen(duration=10, silence_timeout=1.8, show_errors=True, debug=True)

    if text:
        print("✅ Recognized:", text)
    else:
        print("❌ Speech was not recognized.")


if __name__ == "__main__":
    show_devices()
    test_volume()
    test_recognition()
