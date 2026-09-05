# JARVIS - Local AI Voice Assistant

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white" alt="Python Version">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey" alt="Platform">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/Status-Active-brightgreen" alt="Status">
</p>

A fully local, privacy-focused voice assistant for your laptop. JARVIS runs entirely on your machine with optional cloud AI (Groq) for natural language understanding. Features wake-word activation, system control, productivity tools, and multi-language support.

---

## ✨ Features

### 🎤 Voice Interaction
- **Wake-word activation** — Say "Jarvis" to start listening
- **Continuous conversation mode** — Stay in active listening after wake word
- **Barge-in support** — Say "stop" to interrupt speech instantly
- **Multi-language** — English, Hindi, Gujarati (native + Roman script)
- **Configurable voice rate & volume** — Adjust TTS speed to preference

### 🛠 System Control
| Command | Action |
|---------|--------|
| `set volume 50` / `mute` / `unmute` | System volume control |
| `set brightness 70` | Screen brightness (may need admin) |
| `open chrome` / `open notepad` / `open calculator` | Launch applications |
| `search web for python tutorials` | Web search & open results |

### 📝 Productivity Tools
- **Notes** — `note buy milk`, `show notes`
- **Tasks/Todos** — `todo call mom`, `show tasks`, `done call mom`
- **Reminders** — `remind me in 10 minutes to drink water`, `show reminders`
- **Calendar** — `add event meeting today at 6:30 pm`, `today events`
- **Contacts** — `remember contact DK is +91...`, `show contacts`

### 📱 Communication
- **WhatsApp Web** — `whatsapp message DK hi` (opens draft in browser)
- **Android via ADB** — `call DK`, `sms DK hi`, `whatsapp message DK hi`

### 🔒 Privacy & Data
- **Local-first** — All data stored in SQLite (`data/jarvis.db`)
- **No cloud sync** — Your notes, contacts, history never leave your machine
- **Wipe command** — `forget everything` deletes all local data instantly
- **Logging toggle** — `don't log` / `do log` to control history recording

---

## 🏗 Architecture

```
jarvis_1.0/
├── main.py                 # Entry point (v3 or legacy)
├── jarvis.py               # Simple launcher
├── tray_app.py             # System tray icon (optional)
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variables template
│
├── config/                 # Configuration
│   └── settings.py         # Model lists, API keys (legacy)
│
├── jarvis_v3/              # Core v3 architecture
│   ├── app.py              # Main loop, wake-word, routing
│   ├── config.py           # Dataclass config (env-driven)
│   ├── store.py            # SQLite storage (contacts, notes, tasks, etc.)
│   ├── tool_registry.py    # Tool dispatching
│   └── tools_*.py          # Built-in tools (help, privacy)
│
├── services/               # Business logic
│   └── ai_service.py       # Groq multi-model pipeline + memory
│
├── models/                 # LLM clients
│   └── groq_client.py      # Groq API wrapper
│
├── router/                 # Model selection
│   └── router.py           # Fast/power/safety model routing
│
├── evaluator/              # Response quality
│   └── evaluator.py        # Selects best model response
│
├── tools/                  # 20+ local action tools
│   ├── registry.py         # Tool dispatcher & keywords
│   ├── apps.py             # App launching
│   ├── audio.py            # Microphone selection
│   ├── brightness.py       # Screen brightness
│   ├── browser.py          # Web search & open
│   ├── calendar_local.py   # Local calendar events
│   ├── contacts.py         # Contact management
│   ├── hotkey.py           # Ctrl+Space toggle
│   ├── pim.py              # Notes, tasks, reminders
│   ├── privacy.py          # Data wipe, logging toggle
│   ├── system_audio.py     # Volume control
│   ├── web_search.py       # Search result handling
│   ├── whatsapp_*.py       # WhatsApp Web & Android
│   ├── phone_android.py    # ADB call/SMS/WhatsApp
│   └── ...                 # agenda, confirm, messaging, etc.
│
├── voice/                  # Speech I/O
│   ├── speech_to_text.py   # Google STT (multi-lang)
│   ├── text_to_speech.py   # pyttsx3 TTS (Windows SAPI)
│   └── microphone_test.py  # Debug mic levels
│
├── wake/                   # Wake word detection
│   └── wake_word.py        # Simple keyword matching
│
├── utils/                  # Utilities
│   ├── language.py         # Language detection & response
│   ├── logger.py           # Structured logging
│   ├── realtime_info.py    # Date/time/weather context
│   └── system_commands.py  # OS command helpers
│
├── memory/                 # Conversation memory
│   └── memory.py           # Short-term context store
│
└── data/                   # Runtime data (gitignored)
    ├── jarvis.db           # SQLite database
    ├── memory.json         # Legacy memory
    ├── reminders.json      # Legacy reminders
    └── logs/               # Application logs
```

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+** (tested on 3.14)
- **Windows 10/11** (primary), Linux/macOS (partial support)
- **Microphone** for voice input
- **Groq API key** (free at [console.groq.com](https://console.groq.com))

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/darshkheni007/JARVIS-1.0.git
cd JARVIS-1.0

# 2. Create virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API key
copy .env.example .env
# Edit .env and add your GROQ_API_KEY

# 5. Run JARVIS
python main.py
```

### Windows Quick Launch
Double-click `start_jarvis.bat` (edit paths first) or create a shortcut:
```bat
@echo off
cd /d "%~dp0"
python main.py
```

---

## ⚙️ Configuration

### Environment Variables (`.env`)
```env
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxx  # Required for AI responses
```

### Runtime Settings (stored in `data/jarvis.db`)
| Setting | Default | Description |
|---------|---------|-------------|
| `wake_word` | `jarvis` | Wake word (change in `jarvis_v3/config.py`) |
| `voice_rate` | `235` | TTS speed (words/min) — `set voice rate 200` |
| `language` | `English` | Response language |
| `log_enabled` | `true` | Store conversation history |
| `hotkey_enabled` | `false` | Ctrl+Space to activate |

### Model Selection (`jarvis_v3/config.py` defaults)
- **Wake listen**: 5 seconds
- **Command listen**: 12 seconds
- **Active empty limit**: 2 (auto-exit after 2 empty listens)
- **Answer without wake word**: Enabled

---

## 🎮 Usage Guide

### Basic Commands
| Command | Description |
|---------|-------------|
| `Jarvis` | Wake word — activates listening |
| `stop` | Stop current speech |
| `exit` / `quit` / `goodbye` | Shutdown JARVIS |
| `help` | List available commands |

### Productivity Examples
```
# Notes
"note buy groceries"
"show notes"

# Tasks
"todo finish report by 5pm"
"show tasks"
"done finish report"

# Reminders
"remind me in 30 minutes to stretch"
"show reminders"

# Calendar
"add event team meeting tomorrow 10am"
"today events"

# Contacts
"remember contact Priya is +919876543210"
"show contacts"
```

### System Control
```
"set volume 40"
"mute"
"unmute"
"set brightness 80"
"open chrome"
"open notepad"
"search web for machine learning"
```

### Communication
```
# WhatsApp Web (opens browser draft)
"whatsapp message Priya hello"

# Android via ADB (phone connected via USB)
"call Priya"
"sms Priya on my way"
"whatsapp message Priya hello"
```

### Privacy
```
"don't log"          # Disable history recording
"do log"             # Enable history recording
"clear history"      # Delete conversation history
"forget everything"  # WIPE ALL DATA (contacts, notes, tasks, reminders, history)
```

### Language
```
"speak in hindi"           # Hindi responses
"speak in gujarati"        # Gujarati responses
"speak in roman hindi"     # Hindi in English script
"speak in english"         # Back to English
```

---

## 🔧 Development

### Running Tests
```bash
# No formal test suite yet — run manually:
python -m voice.microphone_test    # Test microphone levels
python -m voice.speech_to_text     # Test STT
python -m voice.text_to_speech     # Test TTS
```

### Adding New Tools
1. Create `tools/your_tool.py` with a function `your_tool(prompt: str) -> str | None`
2. Add keyword to `TOOL_KEYWORDS` in `tools/registry.py`
3. Import and append function to `TOOLS` list in `tools/registry.py`

### Project Structure for Contributors
- **Core loop**: `jarvis_v3/app.py`
- **Tools**: `tools/registry.py` + individual tool files
- **AI pipeline**: `services/ai_service.py` → `models/groq_client.py`
- **Storage**: `jarvis_v3/store.py` (SQLite)
- **Config**: `jarvis_v3/config.py` (dataclass, env-driven)

---

## 🛡 Privacy & Security

### Data Storage
- **All data local** — SQLite database at `data/jarvis.db`
- **No telemetry** — No usage data sent anywhere
- **API key only** — Only Groq API key leaves machine (for LLM calls)

### API Key Safety
- **Never commit `.env`** — Added to `.gitignore`
- **Use `.env.example`** — Template for collaborators
- **Rotate keys** — Regenerate at [console.groq.com](https://console.groq.com) if exposed

### Microphone Access
- JARVIS requests microphone permission on first run
- Only activates on wake word or hotkey (Ctrl+Space)
- No background recording

---

## 🐛 Troubleshooting

### Common Issues

| Problem | Solution |
|---------|----------|
| "No module named 'groq'" | `pip install -r requirements.txt` |
| Microphone not detected | Run `python -m voice.microphone_test`, check Windows Privacy Settings → Microphone |
| "All models failed" | Check `GROQ_API_KEY` in `.env`, verify internet connection |
| Wake word not triggering | Speak clearly, reduce background noise, check `wake_listen_seconds` in config |
| TTS not speaking | Windows: ensure SAPI voices installed. Linux: `sudo apt install espeak` |
| Brightness control fails | Run as Administrator (Windows UAC requirement) |
| ADB commands fail | Enable USB Debugging on phone, `adb devices` shows device |

### Debug Mode
```bash
# Enable debug logging in voice/speech_to_text.py
listen(..., debug=True, show_errors=True)
```

### Logs
- Application logs: `data/logs/jarvis.log`
- Console output shows real-time mic levels & recognition

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `groq` | LLM API client |
| `speechrecognition` | Google Speech-to-Text |
| `pyttsx3` | Text-to-Speech (Windows SAPI) |
| `sounddevice` | Audio recording |
| `scipy` | WAV file handling |
| `numpy` | Audio processing |
| `keyboard` | Global hotkey (Ctrl+Space) |

Install all: `pip install -r requirements.txt`

---

## 🗺 Roadmap

- [ ] Plugin system for custom tools
- [ ] Web UI dashboard for data management
- [ ] Offline STT (Vosk/Whisper.cpp)
- [ ] Linux/macOS full support
- [ ] Docker container for easy deployment
- [ ] Unit & integration tests
- [ ] Configuration UI (Tkinter/Qt)

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

### Code Style
- Type hints on all public functions
- Docstrings for classes & complex functions
- Follow existing patterns in `tools/` for new tools

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- [Groq](https://groq.com) for fast LLM inference
- [SpeechRecognition](https://github.com/Uberi/speech_recognition) for STT
- [pyttsx3](https://github.com/nateshmbhat/pyttsx3) for TTS
- [sounddevice](https://python-sounddevice.readthedocs.io) for audio I/O

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/darshkheni007/JARVIS-1.0/issues)
- **Discussions**: [GitHub Discussions](https://github.com/darshkheni007/JARVIS-1.0/discussions)

---

<p align="center">
  Made with ❤️ for local-first AI assistants
</p>