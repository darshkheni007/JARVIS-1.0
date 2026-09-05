from pathlib import Path

from jarvis_v3.store import Store
from jarvis_v3.tools_base import ToolResult


def forget_everything_v3(prompt: str) -> ToolResult | None:
    lower = prompt.lower().strip()
    triggers = [
        "forget everything",
        "forget all",
        "clear everything",
        "wipe data",
        "delete all data",
    ]
    if not any(t in lower for t in triggers):
        return None

    store = Store(Path("data") / "jarvis.db")
    store.wipe_all()
    return ToolResult("Done. I forgot everything stored locally.")

