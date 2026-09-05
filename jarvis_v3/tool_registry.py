from __future__ import annotations

from dataclasses import dataclass

from jarvis_v3.tools_base import ToolFn, ToolResult


@dataclass(frozen=True)
class Tool:
    name: str
    fn: ToolFn


class ToolRegistry:
    def __init__(self, tools: list[Tool]):
        self.tools = tools

    def run(self, prompt: str) -> ToolResult | None:
        for tool in self.tools:
            result = tool.fn(prompt)
            if result:
                return result
        return None

