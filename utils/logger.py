import logging
from pathlib import Path

from memory.memory import get_setting

def get_logger(name="jarvis"):
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    data_dir = Path(__file__).resolve().parents[1] / "data"
    logs_dir = data_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = logs_dir / "jarvis.log"

    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

    if get_setting("log_enabled", True):
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    logger.propagate = False
    return logger
