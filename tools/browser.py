from urllib.parse import quote_plus
import webbrowser

KNOWN_SITES = {
    "google": "https://google.com",
    "youtube": "https://youtube.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "chatgpt": "https://chatgpt.com",
    "neet code": "https://neetcode.io",
    "neetcode": "https://neetcode.io",
    "leet code": "https://leetcode.com",
    "leetcode": "https://leetcode.com",
    "codeforces": "https://codeforces.com",
    "code forces": "https://codeforces.com",
}


def open_site(prompt):
    text = prompt.lower()

    for name, url in KNOWN_SITES.items():
        if name in text:
            webbrowser.open(url)
            return f"Opening {name.title()}."

    if "website" in text:
        query = text.replace("open", "").replace("website", "").strip()

        if query:
            if not query.startswith(("http://", "https://")):
                query = f"https://{query}"

            webbrowser.open(query)
            return f"Opening {query}."

    return None


def search_web(prompt):
    text = prompt.lower().strip()

    # Only run web search when the user explicitly asked to search.
    if "search" not in text and not text.startswith("google "):
        return None

    query = text

    for word in ["search google for", "search for", "google", "search"]:
        query = query.replace(word, "")

    query = query.strip()

    if not query:
        return "What should I search for?"

    url = f"https://google.com/search?q={quote_plus(query)}"
    webbrowser.open(url)
    return f"Searching Google for {query}."


def get_search_link(prompt):
    lower = prompt.lower()

    if "link" not in lower:
        return None

    query = lower.replace("link", "").strip()

    if not query:
        return "Tell me what link you want."

    return f"https://google.com/search?q={quote_plus(query)}"
