import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from voice.speech_to_text import listen

WAKE_WORD = "jarvis"
WAKE_WORDS = ["jarvis", "jervis", "jarvice", "javis", "service", "nh 24"]
WAKE_LISTEN_SECONDS = 5
COMMAND_LISTEN_SECONDS = 12


def detect_wake_word(duration=WAKE_LISTEN_SECONDS):
    print("[WAKE] Waiting for 'Jarvis'...")

    while True:
        text = listen(duration=duration, silence_timeout=1.0, show_errors=True)

        if not text:
            print("[HEARD] Nothing recognized.")
            continue

        text = text.lower()
        print("[HEARD]", text)

        for wake_word in WAKE_WORDS:
            if wake_word in text:
                print("[WAKE] Wake word detected.")
                return text.replace(wake_word, "", 1).strip()


if __name__ == "__main__":
    from main import clean_text, run_active_session
    from voice.text_to_speech import speak

    print("[JARVIS] Jarvis wake test is running.")
    print("[STOP] Say 'Jarvis stop' or 'Jarvis exit' to close.")

    running = True

    while running:
        command = detect_wake_word()

        if not command:
            speak("Yes, how can I help?")
            print("[LISTENING] Listening for your command...")
            command = listen(duration=COMMAND_LISTEN_SECONDS, silence_timeout=1.8)

        command = clean_text(command)
        running = run_active_session(command)
