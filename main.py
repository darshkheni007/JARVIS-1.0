import os

# v3 is the new rebuilt assistant. Set JARVIS_LEGACY=1 to run the old version.
if os.environ.get("JARVIS_LEGACY") != "1":
    from jarvis_v3.app import run_jarvis

    if __name__ == "__main__":
        run_jarvis()
    raise SystemExit(0)

# Legacy below (kept for reference)
from services.ai_service import process_query
from voice.speech_to_text import listen
from voice.text_to_speech import speak, stop_speaking
from utils.system_commands import handle_command, is_system_command
from tools.pim import reminder_tick
from utils.logger import get_logger
from tools.hotkey import is_hotkey_enabled

import threading
import time

WAKE_WORD = "jarvis"
WAKE_WORDS = ["jarvis", "jervis", "jarvice", "javis", "service", "nh 24"]
WAKE_LISTEN_SECONDS = 5
COMMAND_LISTEN_SECONDS = 12
MAX_EMPTY_ACTIVE_LISTENS = 2
ANSWER_WITHOUT_WAKE_WORD = True

ICONS = {
    "jarvis": "\U0001F916",
    "wake": "\U0001F3A7",
    "stop": "\U0001F6D1",
    "heard": "\U0001F442",
    "listen": "\U0001F399",
    "you": "\U0001F5E3",
    "think": "\U0001F9E0",
    "close": "\U0001F44B",
    "sleep": "\U0001F4A4",
    "no": "\u274C",
}

logger = get_logger("jarvis")

EXIT_COMMANDS = [
    "stop",
    "exit",
    "quit",
    "close",
    "shutdown",
    "shut down",
    "goodbye",
    "bye",
    "go to sleep",
]


def clean_text(text):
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


def extract_command(prompt):
    prompt = prompt.lower().strip()

    for wake_word in WAKE_WORDS:
        if wake_word in prompt:
            return prompt.replace(wake_word, "", 1).strip()

    return None


def should_exit(command):
    command = command.lower().strip()
    return any(exit_command in command for exit_command in EXIT_COMMANDS)


def handle_user_command(command):
    if is_system_command(command):
        result = handle_command(command)
        if result:
            return result
        return "I heard a command, but I do not support that action yet."

    return process_query(command)


def run_command(command):
    command = clean_text(command)

    if not command:
        print(f"{ICONS['no']} [NO COMMAND] No command heard.")
        speak("I did not hear a command.")
        return True

    if should_exit(command):
        print(f"{ICONS['close']} [CLOSE] Closing Jarvis.")
        stop_speaking()
        speak("Goodbye")
        return False

    print(f"{ICONS['you']} [YOU]", command)
    print(f"{ICONS['think']} [THINKING] Please wait...")
    logger.info("User: %s", command)

    result = clean_text(handle_user_command(command))

    print(f"{ICONS['jarvis']} [JARVIS]", result)
    logger.info("Jarvis: %s", result)
    speak(result)
    print("=" * 50)
    return True


def start_reminder_scheduler(stop_event):
    def loop():
        while not stop_event.is_set():
            try:
                reminder_tick()
            except Exception as error:
                logger.error("Reminder tick failed: %s", error)
            time.sleep(1)

    thread = threading.Thread(target=loop, daemon=True)
    thread.start()
    return thread


def run_active_session(first_command):
    running = run_command(first_command)
    empty_listens = 0

    while running and empty_listens < MAX_EMPTY_ACTIVE_LISTENS:
        print(f"{ICONS['listen']} [LISTENING] Listening for next command...")
        command = listen(
            duration=COMMAND_LISTEN_SECONDS,
            silence_timeout=1.8,
            show_errors=True,
            debug=True,
        )
        command = clean_text(command)

        if not command:
            empty_listens += 1
            print(f"{ICONS['sleep']} [SLEEP] No command heard.")
            continue

        empty_listens = 0

        # Barge-in stop: stop speaking immediately, but keep listening.
        if command.lower().strip() == "stop":
            stop_speaking()
            speak("Okay.")
            continue

        if extract_command(command) is not None:
            command = extract_command(command) or ""

        running = run_command(command)

    if running:
        print(f"{ICONS['sleep']} [SLEEP] Returning to wake-word mode.")

    return running


def main():
    print(f"{ICONS['jarvis']} [JARVIS] Jarvis is running.")
    print(f"{ICONS['wake']} [WAKE] Say 'Jarvis' to activate.")
    print(f"{ICONS['stop']} [STOP] Say 'Jarvis stop' or 'Jarvis exit' to close.")

    stop_event = threading.Event()
    start_reminder_scheduler(stop_event)

    hotkey_event = threading.Event()

    if is_hotkey_enabled():
        try:
            import keyboard

            keyboard.add_hotkey("ctrl+space", lambda: hotkey_event.set())
            print("\u2328\ufe0f [HOTKEY] Ctrl+Space enabled.")
        except Exception as error:
            logger.error("Hotkey init failed: %s", error)
            print("\u2328\ufe0f [HOTKEY] Could not enable hotkey on this system.")

    try:
        running = True

        while running:
            if hotkey_event.is_set():
                hotkey_event.clear()
                speak("Yes?")
                print(f"{ICONS['listen']} [LISTENING] Listening for your command...")
                command = listen(
                    duration=COMMAND_LISTEN_SECONDS,
                    silence_timeout=1.8,
                    show_errors=True,
                    debug=True,
                )
                running = run_active_session(command)
                continue

            print(f"{ICONS['wake']} [WAKE] Listening for wake word...")
            prompt = listen(
                duration=WAKE_LISTEN_SECONDS,
                silence_timeout=1.0,
                show_errors=True,
                debug=True,
            )

            if not prompt:
                print(f"{ICONS['heard']} [HEARD] Nothing recognized.")
                continue

            print(f"{ICONS['heard']} [HEARD]", prompt)

            command = extract_command(prompt)

            if command is None:
                if ANSWER_WITHOUT_WAKE_WORD:
                    print(f"{ICONS['wake']} [WAKE] Wake word missed. Treating speech as command.")
                    running = run_active_session(prompt)
                continue

            print(f"{ICONS['wake']} [WAKE] Wake word detected.")

            if not command:
                speak("Yes, how can I help?")
                print(f"{ICONS['listen']} [LISTENING] Listening for your command...")
                command = listen(
                    duration=COMMAND_LISTEN_SECONDS,
                    silence_timeout=1.8,
                    show_errors=True,
                    debug=True,
                )

            running = run_active_session(command)

    except KeyboardInterrupt:
        print(f"{ICONS['close']} [CLOSE] Closing Jarvis.")
        speak("Goodbye")
    finally:
        stop_event.set()


if __name__ == "__main__":
    main()
