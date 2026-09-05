# Jarvis (Laptop Voice Assistant)

This repo contains two versions:

- **v3 (current)**: run via `main.py` or `jarvis.py` (cleaner architecture, SQLite store)
- **legacy**: run by setting `JARVIS_LEGACY=1`

## Run

PowerShell:

```powershell
& C:/Users/DARSH/AppData/Local/Python/pythoncore-3.14-64/python.exe e:/jarvis/main.py
```

## Basic Commands

- Wake: say `Jarvis`
- Stop speaking: `stop`
- Exit: `exit`
- Help: `help`

## Tools (Examples)

- Notes: `note buy milk`, `show notes`
- Tasks: `todo call mom`, `show tasks`, `done call mom`
- Reminders: `remind me in 10 minutes to drink water`, `show reminders`
- Volume: `set volume 30`, `mute`, `current volume`
- Brightness: `set brightness 70` (may require admin permissions on some devices)
- Calendar: `add event meeting today at 6:30 pm`, `today events`
- Contacts: `remember contact DK is +91...`, `show contacts`
- WhatsApp draft: `whatsapp message DK hi` (opens draft)
- Android phone (ADB): `call DK`, `sms DK hi`, `whatsapp message DK hi`

## Data / Privacy

v3 stores local data in:

- `data/jarvis.db` (contacts, notes, tasks, reminders, history settings)

You can wipe stored data:

- `forget everything`

Legacy mode uses older JSON files under `data/`.

