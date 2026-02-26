# WisprFlow Lite

WisprFlow Lite is a local Windows dictation app with a top-center floating pill UI, rewrite modes, and Hindi-to-English translation support.

## Prerequisites
- Windows 10/11
- Python 3.10+
- Microphone access enabled

## One-time setup
```powershell
cd C:\Users\mohit\.openclaw\workspace\wisprflow-lite
install_once.bat
```

## Run
```powershell
cd C:\Users\mohit\.openclaw\workspace\wisprflow-lite
run.bat
```

## Controls
- Left-click pill: start/stop dictation
- Right-click pill: open menu
- Default hotkey: `Ctrl+Alt+Space`
- Default settings hotkey: `Ctrl+Alt+S`

## Premium UI behavior
- Top-center floating pill with smooth state transitions
- Idle -> Listening -> Processing animations
- Subtle pulse while listening
- Processing shimmer while waiting to paste

## Translation options
Open `Settings` and set `Translation` to:
- `off`: no translation
- `hi->en`: translate detected Hindi to English
- `auto`: auto-translate when Hindi is detected

Optional toggle:
- `Include original Hindi with translated output`

If translation fails (network/provider/library issue), original text is used automatically.

## Accuracy-first defaults
- Model: `small`
- Language: `auto`
- Quality preset: `premium`
- Translation: `auto`
- Rewrite mode: `professional`
- Insert mode: `paste`

## Paste behavior
- Keeps "paste to clicked target after processing"
- Click target is refocused before paste
- Paste uses retry + fallback shortcuts (`Ctrl+V`, `Shift+Insert`)
- Clipboard is restored after insertion

## Settings overview
- Hotkeys
- Whisper model and language
- Quality preset (`fast`/`premium`)
- Translation mode (`off`/`hi->en`/`auto`)
- Include original Hindi toggle
- Rewrite and insert modes
- Paste-to-clicked-target, settle delay, paste retries

## Smoke checks
```powershell
cd C:\Users\mohit\.openclaw\workspace\wisprflow-lite
.\.venv\Scripts\python -m compileall app.py audio.py config.py inserter.py rewrite.py settings_gui.py transcribe.py translation.py
.\.venv\Scripts\python -c "from translation import TranslationService; from rewrite import rewrite_text; svc=TranslationService(); out=svc.maybe_translate('नमस्ते दुनिया', mode='auto'); print('rewrite:', rewrite_text('um i wanna ship this now', 'professional')); print('translation_result_safe:', out.encode('unicode_escape').decode('ascii'))"
```
