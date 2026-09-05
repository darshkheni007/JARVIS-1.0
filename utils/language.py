from memory.memory import get_setting, set_setting

HINDI_TEXT = "Hindi"
GUJARATI_TEXT = "Gujarati"
ROMAN_HINDI_TEXT = "Roman Hindi"
ROMAN_GUJARATI_TEXT = "Roman Gujarati"

HINDI_HINTS = [
    "hindi",
    "\u0939\u093f\u0902\u0926\u0940",
    "\u0939\u093f\u0928\u094d\u0926\u0940",
    "\u092c\u0924\u093e\u0913",
    "\u091c\u0935\u093e\u092c",
]

GUJARATI_HINTS = [
    "gujarati",
    "\u0a97\u0ac1\u0a9c\u0ab0\u0abe\u0aa4\u0ac0",
    "\u0a9c\u0ab5\u0abe\u0aac",
    "\u0a95\u0ab9\u0acb",
]

ENGLISH_HINTS = ["english", "reply in english", "speak english"]


def detect_language_request(prompt):
    text = prompt.lower()
    raw = prompt

    if "roman hindi" in text or "hinglish" in text:
        return ROMAN_HINDI_TEXT

    if "roman gujarati" in text or "gujlish" in text:
        return ROMAN_GUJARATI_TEXT

    if any(hint in text or hint in raw for hint in HINDI_HINTS):
        return HINDI_TEXT

    if any(hint in text or hint in raw for hint in GUJARATI_HINTS):
        return GUJARATI_TEXT

    if any(hint in text for hint in ENGLISH_HINTS):
        return "English"

    return None


def handle_language_command(prompt):
    text = prompt.lower()

    if "auto language" in text or "automatic language" in text:
        set_setting("language", "auto")
        return "Language mode is now automatic."

    requested = detect_language_request(prompt)

    if not requested:
        return None

    language_command_words = [
        "speak",
        "reply",
        "answer",
        "language",
        "mein",
        "me",
        "\u092e\u0947\u0902",
        "\u0aae\u0abe\u0a82",
    ]

    if any(word in text or word in prompt for word in language_command_words):
        set_setting("language", requested)
        return f"Done. I will reply in {requested}."

    return None


def get_response_language(prompt):
    saved_language = get_setting("language", "English")

    if saved_language and saved_language != "auto":
        return language_instruction(saved_language)

    requested = detect_language_request(prompt)

    if requested:
        return language_instruction(requested)

    return "English unless the user explicitly asks for another language"


def language_instruction(language):
    if language == HINDI_TEXT:
        return (
            "simple conversational Hindi in Devanagari script. "
            "Use short daily words, avoid heavy Sanskrit/Urdu, and sound natural."
        )

    if language == GUJARATI_TEXT:
        return (
            "simple conversational Gujarati in Gujarati script. "
            "Use short daily words and avoid literal translation from English."
        )

    if language == ROMAN_HINDI_TEXT:
        return (
            "Roman Hindi / Hinglish. Use English letters, simple spoken Hindi, "
            "and keep technical words in English."
        )

    if language == ROMAN_GUJARATI_TEXT:
        return (
            "Roman Gujarati / Gujlish. Use English letters, simple spoken Gujarati, "
            "and keep technical words in English."
        )

    return "English"
