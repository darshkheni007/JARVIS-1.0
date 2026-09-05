import threading
import time
from pathlib import Path

from jarvis_v3.config import load_config
from jarvis_v3.store import Store
from jarvis_v3.tool_registry import Tool, ToolRegistry
from jarvis_v3.tools_help import help_tool
from jarvis_v3.tools_base import ToolResult
from jarvis_v3.tools_privacy import forget_everything_v3

from voice.speech_to_text import listen
from voice.text_to_speech import speak, stop_speaking

# Reuse existing tools (already implemented in repo)
from tools.registry import handle_tool_command, is_tool_command
from services.ai_service import process_query
from tools.pim import reminder_tick


def clean_text(text: str) -> str:
    if not text:
        return ""
    for ch in ["**", "*", "#", "`"]:
        text = text.replace(ch, "")
    return " ".join(text.split()).strip()


def build_registry() -> ToolRegistry:
    tools = [
        Tool("help", help_tool),
        Tool("forget_everything", forget_everything_v3),
    ]
    return ToolRegistry(tools)


def run_jarvis():
    config = load_config()
    store = Store(Path("data") / "jarvis.db")
    registry = build_registry()

    icons = {
        "jarvis": "\U0001F916",
        "wake": "\U0001F3A7",
        "listen": "\U0001F399",
        "heard": "\U0001F442",
        "think": "\U0001F9E0",
        "close": "\U0001F44B",
        "sleep": "\U0001F4A4",
    }

    stop_event = threading.Event()

    def reminder_loop():
        while not stop_event.is_set():
            try:
                reminder_tick()
            except Exception:
                pass
            time.sleep(1)

    threading.Thread(target=reminder_loop, daemon=True).start()

    print(f"{icons['jarvis']} [JARVIS] Jarvis v3 is running.")
    print(f"{icons['wake']} [WAKE] Say '{config.wake_word}' to activate.")
    print("🛑 [STOP] Say 'stop' to stop speaking, 'exit' to close.")

    wake_words = [config.wake_word, "jervis", "jarvice", "javis", "service", "nh 24"]

    def extract(prompt: str) -> str | None:
        lower = prompt.lower()
        for w in wake_words:
            if w in lower:
                return lower.replace(w, "", 1).strip()
        return None

    def respond(user_text: str) -> bool:
        user_text = clean_text(user_text)
        if not user_text:
            speak("I did not hear a command.")
            return True

        if user_text.lower().strip() == "stop":
            stop_speaking()
            speak("Okay.")
            return True

        if any(x in user_text.lower() for x in ["exit", "quit", "close", "shutdown"]):
            stop_speaking()
            speak("Goodbye")
            return False

        # v3 registry (help etc.)
        tr = registry.run(user_text)
        if tr:
            print(f"{icons['jarvis']} [JARVIS]", tr.text)
            if tr.speak:
                speak(tr.text)
            store.add_history(user_text, tr.text)
            return True

        # Existing tool layer (fast local actions)
        if is_tool_command(user_text):
            result = handle_tool_command(user_text)
            if result:
                result = clean_text(result)
                print(f"{icons['jarvis']} [JARVIS]", result)
                speak(result)
                store.add_history(user_text, result)
                return True
            fallback = "I heard a command, but I do not support that action yet."
            print(f"{icons['jarvis']} [JARVIS]", fallback)
            speak(fallback)
            store.add_history(user_text, fallback)
            return True

        # AI
        print(f"{icons['think']} [THINKING] Please wait...")
        answer = clean_text(process_query(user_text))
        if not answer:
            answer = "Sorry, I could not generate a response."
        print(f"{icons['jarvis']} [JARVIS]", answer)
        speak(answer)
        store.add_history(user_text, answer)
        return True

    try:
        running = True
        while running:
            print(f"{icons['wake']} [WAKE] Listening for wake word...")
            heard = listen(duration=config.wake_listen_seconds, show_errors=False, debug=True)
            if not heard:
                print(f"{icons['heard']} [HEARD] Nothing recognized.")
                continue
            print(f"{icons['heard']} [HEARD]", heard)
            cmd = extract(heard)
            if cmd is None:
                if config.answer_without_wake_word:
                    running = respond(heard)
                continue
            if not cmd:
                speak("Yes, how can I help?")
                print(f"{icons['listen']} [LISTENING] Listening for your command...")
                cmd = listen(duration=config.command_listen_seconds, show_errors=False, debug=True)
            running = respond(cmd)
            empty = 0
            while running and empty < config.active_empty_limit:
                print(f"{icons['listen']} [LISTENING] Listening for next command...")
                nxt = listen(duration=config.command_listen_seconds, show_errors=False, debug=True)
                nxt = clean_text(nxt)
                if not nxt:
                    empty += 1
                    print(f"{icons['sleep']} [SLEEP] No command heard.")
                    continue
                empty = 0
                running = respond(nxt)
    finally:
        stop_event.set()
