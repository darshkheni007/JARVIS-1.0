from tools.registry import handle_tool_command, is_tool_command


def is_system_command(prompt):
    return is_tool_command(prompt)


def handle_command(prompt):
    result = handle_tool_command(prompt)
    return result
