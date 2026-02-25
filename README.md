# WisprFlow Lite (MVP)

Windows-first desktop dictation tool inspired by Wispr-style flow.

## What it does
- Global hotkey to start/stop dictation (`Ctrl+Alt+Space` default)
- Local transcription with `faster-whisper`
- Inserts text into your current active app (paste by default)
- Rewrite modes: `raw`, `concise`, `professional`
- Tray app + settings window

## Project structure
- `app.py` - main tray app + hotkeys
- `audio.py` - microphone recording
- `transcribe.py` - faster-whisper wrapper
- `rewrite.py` - rewrite logic
- `inserter.py` - text insertion to active app
- `settings_gui.py` - minimal settings UI
- `config.py` - config load/save

## Setup
```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run
```bash
python app.py
```

Or on Windows:
```bash
quick_start.bat
```

## Hotkeys (default)
- Dictate toggle: `Ctrl+Alt+Space`
- Open settings: `Ctrl+Alt+S`

## Settings
Run `python settings_gui.py` (or use tray -> Settings) to change:
- Hotkeys
- Whisper model size (`tiny/base/small/medium`)
- Rewrite mode (`raw/concise/professional`)
- Insert mode (`paste/type`)

## Smoke test
```bash
python demo_pipeline.py
```

## Notes
- First run may download Whisper model files.
- For best speed on CPU, use `base` or `small`.
- Some apps block simulated typing; default clipboard paste is most reliable.

## Production TODO
1. Add streaming partial transcription (live words while speaking)
2. Add wake-word / always-on mode
3. Better punctuation and sentence segmentation with LLM post-process
4. Add per-app profiles and shortcuts
5. Add latency profiler + async queue tuning
6. Add packaged installer (PyInstaller/MSI)
7. Add encrypted local settings and analytics opt-in
