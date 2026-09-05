import os
import subprocess

APP_COMMANDS = {
    "notepad": "notepad",
    "calculator": "calc",
    "paint": "mspaint",
    "command prompt": "cmd",
    "cmd": "cmd",
    "powershell": "powershell",
    "chrome": "chrome",
    # Opens WhatsApp if installed (WhatsApp Desktop / protocol handler).
    "whatsapp": "whatsapp:",
}


def open_app(prompt):
    text = prompt.lower()

    for name, command in APP_COMMANDS.items():
        if name in text:
            try:
                if command == "chrome":
                    os.system("start chrome")
                elif command.endswith(":"):
                    os.system(f"start {command}")
                else:
                    subprocess.Popen(command, shell=True)
                return f"Opening {name.title()}."
            except Exception as error:
                return f"I could not open {name}: {error}"

    return None
