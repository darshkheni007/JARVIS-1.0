import re
import time

from memory.memory import recall_fact
from tools.confirm import clear_pending, get_pending, set_pending


def _parse_send(prompt):
    # Examples:
    # send whatsapp to dk hi
    # whatsapp send dk hi
    text = prompt.strip()
    lower = text.lower().strip()

    # Allow filler words like "now", "please", "jarvis" at the start.
    lower = re.sub(r"^(jarvis\s+)?(now\s+)?(please\s+)?", "", lower).strip()

    m = re.match(r"^send whatsapp to (.+?) (.+)$", lower)
    if not m:
        m = re.match(r"^whatsapp send (.+?) (.+)$", lower)
    if not m:
        return None

    who = m.group(1).strip().lower()
    message = text

    # Best-effort preserve original casing after the name
    parts = re.split(re.escape(who), text, flags=re.IGNORECASE, maxsplit=1)
    if len(parts) == 2:
        message = parts[1].strip()
        message = re.sub(r"^(to\s+)?", "", message, flags=re.IGNORECASE).strip()

    return who, message


def _send_via_whatsapp_web(contact_name, message):
    # Lazy import so Jarvis can run without these packages installed.
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
    from selenium.webdriver.chrome.service import Service

    options = webdriver.ChromeOptions()
    options.add_argument("--disable-notifications")
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    wait = WebDriverWait(driver, 60)

    driver.get("https://web.whatsapp.com/")

    # Wait until either QR appears or the search box appears.
    # If QR appears, user must scan it once.
    try:
        wait.until(
            EC.any_of(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[contenteditable='true'][data-tab]")),
                EC.presence_of_element_located((By.CSS_SELECTOR, "canvas")),
            )
        )
    except Exception:
        driver.quit()
        raise

    # Now wait for the main search box (logged in).
    search = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div[contenteditable='true'][data-tab]")))
    search.click()
    search.send_keys(contact_name)
    time.sleep(1.2)
    search.send_keys(Keys.ENTER)

    # Message box
    msg_box = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div[contenteditable='true'][data-tab='10']")))
    msg_box.click()
    msg_box.send_keys(message)
    msg_box.send_keys(Keys.ENTER)

    time.sleep(1)
    driver.quit()


def whatsapp_send_web(prompt):
    # Confirmation flow:
    # 1) "send whatsapp to DK hi" -> prepares pending action
    # 2) "confirm send" -> executes
    lower = prompt.lower().strip()

    if lower in ["cancel", "cancel send", "cancel message"]:
        clear_pending()
        return "Cancelled."

    if lower in ["confirm send", "confirm message", "yes confirm"]:
        pending = get_pending()
        if not pending or pending.get("type") != "whatsapp_send":
            return "There is nothing to confirm."
        payload = pending.get("payload", {})
        clear_pending()
        name = payload.get("name")
        message = payload.get("message")
        if not name or not message:
            return "Pending message is invalid."

        phone = recall_fact(f"contact:{name}")
        if not phone:
            return "I do not know that contact. Say: remember contact DK is +91XXXXXXXXXX"

        # For WhatsApp Web we search by contact name (not phone).
        _send_via_whatsapp_web(name, message)
        return f"Message sent to {name}."

    parsed = _parse_send(prompt)
    if not parsed:
        return None

    name, message = parsed
    # Require contact exists (so user is explicit and we avoid random sends)
    phone = recall_fact(f"contact:{name}")
    if not phone:
        return "I do not know that contact. Say: remember contact DK is +91XXXXXXXXXX"

    set_pending("whatsapp_send", {"name": name, "message": message}, ttl_seconds=30)
    return f"Ready to send '{message}' to {name}. Say 'confirm send' to send, or 'cancel'."
