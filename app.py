from __future__ import annotations

import logging
import threading
from datetime import datetime
from pathlib import Path

import keyboard
import pystray
from PIL import Image, ImageDraw

from audio import AudioRecorder
from config import load_config
from inserter import insert_text
from rewrite import rewrite_text
from settings_gui import SettingsWindow
from transcribe import Transcriber

ROOT = Path(__file__).resolve().parent
LOG_DIR = ROOT / "logs"
TEMP_DIR = ROOT / "temp"
LOG_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "wisprflow-lite.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


class DictationApp:
    def __init__(self):
        self.cfg = load_config()
        self.recorder = AudioRecorder(sample_rate=self.cfg["sample_rate"])
        self.transcriber = Transcriber(
            model_size=self.cfg["model_size"],
            device=self.cfg["device"],
        )
        self.recording = False
        self.lock = threading.Lock()
        self.icon = None

    def toggle_recording(self):
        with self.lock:
            if not self.recording:
                self.recording = True
                logging.info("Recording started")
                try:
                    self.recorder.start()
                except Exception as exc:
                    self.recording = False
                    logging.exception("Failed to start recording: %s", exc)
                return

            self.recording = False
            logging.info("Recording stopped")

        threading.Thread(target=self._process_recording, daemon=True).start()

    def _process_recording(self):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        wav_path = TEMP_DIR / f"clip_{stamp}.wav"

        try:
            self.recorder.stop(wav_path)
            text = self.transcriber.transcribe(wav_path)
            rewritten = rewrite_text(text, self.cfg["rewrite_mode"])
            insert_text(rewritten, mode=self.cfg["insert_mode"])
            logging.info("Inserted text (%d chars)", len(rewritten))
        except Exception as exc:
            logging.exception("Processing failed: %s", exc)

    def _create_icon(self):
        image = Image.new("RGB", (64, 64), color=(20, 20, 20))
        d = ImageDraw.Draw(image)
        d.ellipse((12, 12, 52, 52), fill=(30, 144, 255))
        d.rectangle((28, 20, 36, 42), fill=(255, 255, 255))
        d.rectangle((24, 42, 40, 46), fill=(255, 255, 255))
        return image

    def _open_settings(self, icon=None, item=None):
        SettingsWindow().run()

    def _quit(self, icon, item):
        logging.info("Quit requested")
        keyboard.clear_all_hotkeys()
        icon.stop()

    def run(self):
        hotkey = self.cfg["hotkey"]
        settings_hotkey = self.cfg["settings_hotkey"]
        keyboard.add_hotkey(hotkey, self.toggle_recording)
        keyboard.add_hotkey(settings_hotkey, lambda: threading.Thread(target=self._open_settings, daemon=True).start())
        logging.info("Hotkeys registered: record=%s settings=%s", hotkey, settings_hotkey)

        menu = pystray.Menu(
            pystray.MenuItem("Settings", self._open_settings),
            pystray.MenuItem("Quit", self._quit),
        )
        self.icon = pystray.Icon("wisprflow-lite", self._create_icon(), "WisprFlow Lite", menu)
        self.icon.run()


if __name__ == "__main__":
    print("WisprFlow Lite running. Hotkey: Ctrl+Alt+Space (default)")
    print("Open settings hotkey: Ctrl+Alt+S")
    DictationApp().run()
