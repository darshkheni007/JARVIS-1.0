from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class ToolResult:
    text: str
    speak: bool = True


ToolFn = Callable[[str], ToolResult | None]

