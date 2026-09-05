import os
from dataclasses import dataclass


@dataclass(frozen=True)
class JarvisConfig:
    wake_word: str = "jarvis"
    wake_listen_seconds: int = 5
    command_listen_seconds: int = 12
    active_empty_limit: int = 2
    answer_without_wake_word: bool = True
    timezone_label: str = "IST"

    groq_api_key: str | None = None


def load_config() -> JarvisConfig:
    return JarvisConfig(groq_api_key=os.environ.get("GROQ_API_KEY"))

