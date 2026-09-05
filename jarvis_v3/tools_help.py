from jarvis_v3.tools_base import ToolResult


def help_tool(prompt: str) -> ToolResult | None:
    text = prompt.lower().strip()
    if text not in ["help", "what can you do", "features", "commands"]:
        return None

    return ToolResult(
        text=(
            "Here are some things I can do:\n"
            "- open apps/websites (open chrome, open whatsapp, open youtube)\n"
            "- web search (search for ... , open first result for ...)\n"
            "- notes/tasks/reminders (note ..., todo ..., remind me in 10 minutes to ...)\n"
            "- volume/brightness (set volume 30, mute, set brightness 70)\n"
            "- calendar (add event <title> today at 6:30 pm, today events)\n"
            "- contacts (remember contact DK is +91..., show contacts)\n"
            "- Android phone actions via ADB (call DK, sms DK hi, whatsapp message DK hi)\n"
            "- privacy (forget everything, clear history, dont log)\n"
        )
    )

