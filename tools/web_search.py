import re
import json
from pathlib import Path
from urllib.parse import quote_plus, urlparse
import webbrowser

import requests
from bs4 import BeautifulSoup

from utils.logger import get_logger

logger = get_logger("jarvis.web_search")

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(exist_ok=True)
SEARCH_CACHE = DATA_DIR / "last_search.json"


def _clean_query(prompt):
    text = prompt.strip()
    lower = text.lower()
    for prefix in [
        "open first result for",
        "open first result",
        "first result for",
        "search web for",
        "search for",
        "search",
    ]:
        if lower.startswith(prefix):
            return text[len(prefix) :].strip()
    return text


def _is_http_url(url):
    try:
        parsed = urlparse(url)
        return parsed.scheme in ["http", "https"] and bool(parsed.netloc)
    except Exception:
        return False


def open_first_result(prompt):
    lower = prompt.lower().strip()

    if not (
        lower.startswith("open first result")
        or "open first result" in lower
        or lower.startswith("first result")
    ):
        return None

    query = _clean_query(prompt)
    if not query:
        return "What should I search for?"

    try:
        url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
        response = requests.get(url, timeout=8, headers={"User-Agent": "Jarvis/1.0"})
        response.raise_for_status()
    except Exception as error:
        logger.error("Search failed: %s", error)
        return "Web search failed."

    soup = BeautifulSoup(response.text, "lxml")
    link = soup.select_one("a.result__a")

    if not link or not link.get("href"):
        return "I could not find a result."

    href = link.get("href")

    # DuckDuckGo sometimes returns direct URLs and sometimes redirects.
    if not _is_http_url(href):
        m = re.search(r"uddg=([^&]+)", href)
        if m:
            href = requests.utils.unquote(m.group(1))

    if not _is_http_url(href):
        return "I could not extract the result link."

    title = link.get_text(" ", strip=True)[:120]
    webbrowser.open(href)
    try:
        SEARCH_CACHE.write_text(
            json.dumps({"query": query, "results": [{"title": title, "url": href}]}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass
    return f"Opening: {title}. Source: {href}"


def open_result_number(prompt):
    lower = prompt.lower().strip()
    if not (lower.startswith("open result ") or lower.startswith("open second result") or lower.startswith("open 2nd result")):
        return None

    number = 2
    m = re.search(r"open result (\d+)", lower)
    if m:
        number = int(m.group(1))
    elif "second" in lower or "2nd" in lower:
        number = 2

    if not SEARCH_CACHE.exists():
        return "No recent search results to open."

    try:
        data = json.loads(SEARCH_CACHE.read_text(encoding="utf-8"))
    except Exception:
        return "No recent search results to open."

    results = data.get("results", [])
    if not results or number < 1 or number > len(results):
        return "That result number is not available."

    item = results[number - 1]
    url = item.get("url")
    title = item.get("title", "result")
    if not url:
        return "That result does not have a URL."

    webbrowser.open(url)
    return f"Opening: {title}. Source: {url}"
