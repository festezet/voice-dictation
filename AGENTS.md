# AGENTS.md

## Project Overview

**Voice Dictation System** is a complete voice-to-text solution with GPU-accelerated Whisper transcription. It offers three usage modes: a Claude Code voice input terminal, a GUI application, and a CLI with global hotkeys. Designed for seamless system-wide voice input on Linux.

## Key Facts

- **Author**: Fabrice Estezet
- **Stack**: Python 3, Whisper (GPU), PyAudio, Tkinter, pynput, xdotool
- **License**: Personal use
- **Status**: Production

## Architecture

```
claude_voice_input.py       → Voice input for Claude Code terminal (autostart)
voice_dictation_gui.py      → Tkinter GUI with visual logs
voice_dictation.py          → CLI with global hotkeys (F9/F10)
20_scripts/                    → Launcher scripts and autostart management
```

## Usage Modes

1. **Claude Code Integration**: Auto-starts at Linux login, transcribes speech directly into Claude Code terminal
2. **GUI Mode**: Tkinter interface with start/stop buttons and transcription history
3. **CLI Mode**: Global hotkeys (F9 to record, F10 to quit), auto-types at cursor position

## Key Integration

- Uses a Docker-hosted Whisper GPU server on `localhost:9001` for transcription
- Auto-paste via xdotool (simulates typing at cursor position)
- Clipboard integration via xclip
- Systemd and desktop autostart support

## Skills Demonstrated

- Speech recognition pipeline with Whisper API integration
- System-level Linux integration (X11, xdotool, xclip, autostart)
- Multi-interface design (GUI, CLI, headless)
- Audio capture with PyAudio
- Process management (systemd services, desktop entries)
