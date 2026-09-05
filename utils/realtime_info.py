import json
from datetime import datetime, timedelta, timezone
from html import unescape
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

from memory.memory import get_setting

INDIA_TIMEZONE = timezone(timedelta(hours=5, minutes=30))

REALTIME_WORDS = [
    "current",
    "latest",
    "today",
    "now",
    "time",
    "date",
    "news",
    "weather",
    "score",
    "price",
    "live",
    "\u0905\u092d\u0940",
    "\u0906\u091c",
    "\u0938\u092e\u092f",
    "\u0aa4\u0abe\u0a9c\u0abe",
    "\u0a86\u0a9c\u0ac7",
    "\u0ab8\u0aae\u0aaf",
]


def is_realtime_question(prompt):
    prompt = prompt.lower()
    return any(word in prompt for word in REALTIME_WORDS)


def get_local_datetime():
    now = datetime.now(INDIA_TIMEZONE)

    return {
        "date": now.strftime("%A, %d %B %Y"),
        "time": now.strftime("%I:%M %p"),
        "timezone": "IST",
    }


def get_requested_language(prompt):
    text = prompt.lower()
    saved_language = get_setting("language", "auto")

    if saved_language != "auto":
        return saved_language

    if "roman hindi" in text or "hinglish" in text:
        return "Roman Hindi"

    if "roman gujarati" in text or "gujlish" in text:
        return "Roman Gujarati"

    if "hindi" in text or "\u0939\u093f\u0902\u0926\u0940" in prompt:
        return "Hindi"

    if "gujarati" in text or "\u0a97\u0ac1\u0a9c\u0ab0\u0abe\u0aa4\u0ac0" in prompt:
        return "Gujarati"

    return "English"


def get_datetime_answer(prompt):
    text = prompt.lower()
    language = get_requested_language(prompt)

    asks_time = "time" in text or "\u0938\u092e\u092f" in prompt or "\u0ab8\u0aae\u0aaf" in prompt
    asks_date = (
        "date" in text
        or "today" in text
        or "\u0906\u091c" in prompt
        or "\u0a86\u0a9c\u0ac7" in prompt
    )

    if not asks_time and not asks_date:
        return None

    current = get_local_datetime()

    if asks_time:
        if language == "Hindi":
            return f"\u0905\u092d\u0940 \u0938\u092e\u092f {current['time']} IST \u0939\u0948."
        if language == "Gujarati":
            return f"\u0ab9\u0aae\u0aa3\u0abe\u0a82 \u0ab8\u0aae\u0aaf {current['time']} IST \u0a9b\u0ac7."
        if language == "Roman Hindi":
            return f"Abhi time {current['time']} IST hai."
        if language == "Roman Gujarati":
            return f"Have time {current['time']} IST che."
        return f"The current time is {current['time']} IST."

    if asks_date:
        if language == "Hindi":
            return f"\u0906\u091c {current['date']} \u0939\u0948."
        if language == "Gujarati":
            return f"\u0a86\u0a9c\u0ac7 {current['date']} \u0a9b\u0ac7."
        if language == "Roman Hindi":
            return f"Aaj {current['date']} hai."
        if language == "Roman Gujarati":
            return f"Aaje {current['date']} che."
        return f"Today is {current['date']}."

    return None


def search_web_summary(query, timeout=6):
    url = f"https://api.duckduckgo.com/?q={quote_plus(query)}&format=json&no_html=1"
    request = Request(url, headers={"User-Agent": "Jarvis/1.0"})

    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8", errors="ignore"))
    except Exception:
        return ""

    answer = payload.get("Answer") or payload.get("AbstractText") or ""

    if answer:
        return unescape(answer).strip()

    related_topics = payload.get("RelatedTopics") or []

    for topic in related_topics:
        if isinstance(topic, dict) and topic.get("Text"):
            return unescape(topic["Text"]).strip()

    return ""


def build_realtime_context(prompt):
    current = get_local_datetime()
    context = [
        f"Current local date: {current['date']}",
        f"Current local time: {current['time']} {current['timezone']}",
    ]

    if is_realtime_question(prompt):
        web_summary = search_web_summary(prompt)

        if web_summary:
            context.append(f"Live web result: {web_summary}")
        else:
            context.append("Live web result: unavailable from the quick lookup.")

    return "\n".join(context)
