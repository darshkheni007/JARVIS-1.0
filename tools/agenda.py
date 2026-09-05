from tools.calendar_local import todays_events
from tools.pim import list_reminders, list_tasks


def agenda(prompt):
    text = prompt.lower().strip()
    if text not in ["today", "agenda", "my day", "what's today", "whats today"]:
        return None

    events = todays_events("today events") or "No events today."
    tasks = list_tasks("show tasks") or "No pending tasks."
    reminders = list_reminders("show reminders") or "No pending reminders."

    return f"{events}\n{reminders}\n{tasks}"

