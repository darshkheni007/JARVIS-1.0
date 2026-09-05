import os
import tempfile

import numpy as np
import scipy.io.wavfile as wav
import sounddevice as sd
import speech_recognition as sr

from tools.audio import get_mic_device

_recognizer = sr.Recognizer()


def record_fixed_duration(duration=8, samplerate=16000):
    device = get_mic_device()
    recording = sd.rec(
        int(duration * samplerate),
        samplerate=samplerate,
        channels=1,
        dtype="int16",
        device=device,
    )
    sd.wait()
    return recording


RECOGNITION_LANGUAGES = ["en-IN", "hi-IN", "gu-IN", "en-US"]


def recognize_recording(recording, samplerate, languages=None):
    languages = languages or RECOGNITION_LANGUAGES
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
            temp_path = temp_file.name

        wav.write(temp_path, samplerate, recording)

        with sr.AudioFile(temp_path) as source:
            audio = _recognizer.record(source)

        last_error = None

        for language in languages:
            try:
                return _recognizer.recognize_google(audio, language=language).strip()
            except sr.UnknownValueError as error:
                last_error = error
                continue

        if last_error:
            raise last_error

        return ""

    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


def listen(
    duration=8,
    samplerate=16000,
    show_errors=False,
    silence_timeout=None,
    energy_threshold=None,
    debug=False,
    detect_silence=False,
):
    try:
        recording = record_fixed_duration(duration=duration, samplerate=samplerate)

        if debug:
            audio_level = np.sqrt(np.mean(recording.astype("float32") ** 2)) / 32768.0
            peak_level = np.max(np.abs(recording.astype("float32"))) / 32768.0
            print(f"\U0001F39A Mic level: {audio_level:.4f}")
            print(f"\U0001F50A Peak level: {peak_level:.4f}")

        return recognize_recording(recording, samplerate)

    except sr.UnknownValueError:
        return ""
    except Exception as error:
        if show_errors:
            print("Speech recognition error:", error)
        return ""
