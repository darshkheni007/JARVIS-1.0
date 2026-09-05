from tools.apps import open_app
from tools.audio import list_microphones, set_microphone
from tools.brightness import brightness_command
from tools.browser import get_search_link, open_site, search_web
from tools.calendar_local import add_event, todays_events
from tools.contacts import forget_contact, show_contacts
from tools.hotkey import disable_hotkey, enable_hotkey
from tools.local import calculate, current_datetime, find_file, recall, remember
from tools.agenda import agenda
from tools.pim import (
    add_note,
    add_reminder,
    add_task,
    complete_task,
    list_notes,
    list_reminders,
    list_tasks,
)
from tools.messaging import send_message
from tools.privacy import clear_history, do_log, dont_log, forget_everything
from tools.system_audio import volume_command
from tools.web_search import open_first_result, open_result_number
from tools.tts_tools import list_voices, set_voice_rate
from tools.whatsapp_compose import remember_contact, whatsapp_compose
from tools.whatsapp_web import whatsapp_send_web
from tools.phone_android import (
    call_contact,
    sms_contact,
    whatsapp_call_contact,
    whatsapp_message_contact,
)
from utils.language import handle_language_command

TOOL_KEYWORDS = [
    "open",
    "search",
    "youtube",
    "google",
    "website",
    "chrome",
    "whatsapp",
    "notepad",
    "calculator",
    "calculate",
    "link",
    "remember",
    "what is my",
    "who is my",
    "find file",
    "search file",
    "time",
    "date",
    "today",
    "language",
    "speak",
    "reply",
    "note",
    "notes",
    "todo",
    "tasks",
    "remind",
    "reminders",
    "microphone",
    "mic",
    "volume",
    "mute",
    "unmute",
    "brightness",
    "message",
    "send message",
    "whatsapp message",
    "whatsapp call",
    "call ",
    "dial ",
    "sms ",
    "text ",
    "message ",
    "remember contact",
    "contacts",
    "show contacts",
    "forget contact",
    "send whatsapp",
    "confirm send",
    "cancel send",
    "add event",
    "calendar",
    "today events",
    "open first result",
    "first result",
    "open result",
    "agenda",
    "clear history",
    "forget",
    "wipe",
    "privacy",
    "logging",
    "hotkey",
    "voices",
    "voice rate",
    "\u0938\u092e\u092f",
    "\u0906\u091c",
    "\u0ab8\u0aae\u0aaf",
    "\u0a86\u0a9c\u0ac7",
]

TOOLS = [
    handle_language_command,
    agenda,
    forget_everything,
    clear_history,
    dont_log,
    do_log,
    list_voices,
    set_voice_rate,
    enable_hotkey,
    disable_hotkey,
    list_microphones,
    set_microphone,
    show_contacts,
    forget_contact,
    remember_contact,
    whatsapp_compose,
    whatsapp_send_web,
    send_message,
    call_contact,
    sms_contact,
    whatsapp_message_contact,
    whatsapp_call_contact,
    remember,
    recall,
    add_note,
    list_notes,
    add_task,
    list_tasks,
    complete_task,
    add_reminder,
    list_reminders,
    add_event,
    todays_events,
    calculate,
    volume_command,
    brightness_command,
    open_first_result,
    open_result_number,
    open_site,
    open_app,
    get_search_link,
    search_web,
    find_file,
    current_datetime,
]


def is_tool_command(prompt):
    text = prompt.lower()
    return any(keyword in text for keyword in TOOL_KEYWORDS)


def handle_tool_command(prompt):
    for tool in TOOLS:
        result = tool(prompt)
        if result:
            return result

    return None
