# MicroReminder

**Context-aware, local-first reminder engine** powered by on-device LLMs, vision models, and speech-to-text. Instead of setting reminders by clock time, MicroReminder watches what's happening — on your screen, in your clipboard, or through your voice — and triggers reminders when the context matches.

Also known as **Sidekick/Nudgie**.

## How It Works

MicroReminder uses three local AI pillars to understand your intent and your environment:

1. **LLM Parsing & Matching** — A local LLM (via [LM Studio](https://lmstudio.ai/)) parses natural-language reminders into structured triggers and actions, then later matches real-world events against those triggers using semantic similarity.

2. **Vision (FastVLM)** — Apple's [FastVLM-0.5B](https://huggingface.co/apple/FastVLM-0.5B) describes screenshots, clipboard images, and live screen captures, turning visual context into text the LLM can reason about.

3. **Voice (Whisper)** — [faster-whisper](https://github.com/SYSTRAN/faster-whisper) with the `turbo` model records and transcribes your voice so you can add reminders or fire events hands-free.

All processing happens locally. No cloud APIs, no data leaves your machine.

## Architecture

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Voice In   │    │   Vision In   │    │  Text/CLI   │
│  (Whisper)   │    │  (FastVLM)   │    │             │
└──────┬───────┘    └──────┬───────┘    └──────┬───────┘
       │                   │                   │
       └───────────────────┼───────────────────┘
                           ▼
                    ┌──────────────┐
                    │  Logic Layer │
                    │  (logic.py)  │
                    │              │
                    │  - add       │
                    │  - match     │
                    │  - notify    │
                    └──────┬───────┘
                           │
               ┌───────────┼───────────┐
               ▼           ▼           ▼
        ┌────────────┐ ┌─────────┐ ┌──────────┐
        │  LLM API   │ │  DB     │ │ System   │
        │ (LM Studio)│ │(SQLite) │ │ Notif.   │
        └────────────┘ └─────────┘ └──────────┘
```

| Module | Purpose |
|---|---|
| `db.py` | SQLAlchemy model — reminders with trigger, action, category, tags, status, and cooldown tracking |
| `llm.py` | LM Studio API client — parses reminders from natural language and matches events to triggers |
| `vision.py` | FastVLM integration — describes images, screenshots, and clipboard content |
| `voice.py` | faster-whisper integration — records and transcribes voice input |
| `logic.py` | Core engine — add reminders, check triggers (with cooldown), monitor screen, send notifications |
| `main.py` | Interactive CLI — type commands to manage reminders, check images, monitor screen |
| `tray_app.py` | System tray UI — background monitoring with pystray, voice input from the menu bar |

## Prerequisites

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)** — fast Python package manager
- **[LM Studio](https://lmstudio.ai/)** — running a local server with a model loaded (default: `qwen/qwen3-4b-2507` on `localhost:1234`)
- **GPU** (recommended) — FastVLM and Whisper benefit significantly from CUDA/MPS acceleration

## Installation

```bash
# Clone the repo
git clone https://github.com/SidSaxena/microreminder.git
cd microreminder

# Install dependencies with uv
uv sync
```

### Model Setup

1. **LM Studio** — Download `qwen3-4b` (or your preferred model) and start the local server on port `1234`.
2. **FastVLM** — The `apple/FastVLM-0.5B` model is automatically downloaded by `transformers` on first run (~1 GB).
3. **Whisper** — The `turbo` model is automatically downloaded by `faster-whisper` on first run (~1.5 GB).

## Usage

### CLI

```bash
uv run python main.py
```

| Command | Description |
|---|---|
| `remind me <text>` | Add a new reminder (parsed by LLM) |
| `list` | Show all active reminders |
| `done <id>` | Mark a reminder as completed |
| `image <path>` | Describe an image file and check triggers |
| `clipboard` | Describe clipboard image and check triggers |
| `monitor [interval]` | Continuously monitor the screen (default: every 10s) |
| `voice` | Record voice input and add a reminder or trigger an event |
| `quit` | Exit the CLI |

**Examples:**

```
> remind me to buy thermal paste when I'm shopping for PC parts
✅ Stored: (id=1) 'buy thermal paste' when 'shopping for PC parts' (category: shopping)

> remind me to give Sam the book when I see Sam
✅ Stored: (id=2) 'give Sam the book' when 'see Sam' (category: meeting)

> I'm at MicroCenter looking at motherboards
⚡ Reminder: buy thermal paste

> image ~/desktop/screenshot.png
👁️ Image description: A shopping cart on a PC parts website showing motherboards and SSDs
⚡ Reminder: buy thermal paste

> monitor 15
👁️ Monitoring screen every 15s... (Press Ctrl+C to stop)
```

### System Tray

```bash
uv run python tray_app.py
```

Runs as a background system tray app with options to:
- **Start/Stop Monitoring** — continuous screen monitoring in the background
- **Voice Reminder** — record a voice reminder from the menu bar
- **Check Clipboard** — describe clipboard image and check triggers
- **List Reminders** — print all active reminders
- **Quit** — exit the app

## Configuration

| Setting | File | Default |
|---|---|---|
| LLM server URL | `llm.py` | `http://localhost:1234/v1/chat/completions` |
| LLM model | `llm.py` | `qwen/qwen3-4b-2507` |
| Vision model | `vision.py` | `apple/FastVLM-0.5B` |
| Whisper model | `voice.py` | `turbo` |
| Trigger cooldown | `logic.py` | 10 seconds |
| Monitor interval | `logic.py` / `tray_app.py` | 10 seconds |
| Database path | `db.py` | `sqlite:///reminders.db` |

## How Triggers Work

Unlike traditional reminder apps that use fixed times, MicroReminder uses **semantic trigger matching**:

1. When you say *"remind me to buy thermal paste when I'm shopping for PC parts"*, the LLM extracts:
   - **Trigger:** `shopping for PC parts`
   - **Action:** `buy thermal paste`
   - **Category:** `shopping`

2. Later, when you type a message, share a screenshot, or your screen shows something related, the event description is sent to the LLM along with all active triggers.

3. The LLM returns which trigger IDs semantically match, and you get a notification.

4. **Cooldown** — Once triggered, the same reminder won't fire again for 10 seconds to avoid spam.

## Notifications

- **macOS** — Uses [`pync`](https://github.com/SeTeM/pync) for native Notification Center alerts
- **Windows/Linux** — Uses [`plyer`](https://github.com/kivy/plyer) for cross-platform notifications

## License

This project is provided as-is for personal use. No formal license has been specified yet.