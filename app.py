from __future__ import annotations

import logging
import math
import threading
from datetime import datetime
from pathlib import Path

import keyboard
import tkinter as tk

from audio import AudioRecorder
from config import load_config
from inserter import insert_text
from rewrite import rewrite_text
from settings_gui import SettingsWindow
from transcribe import Transcriber
from translation import TranslationService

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


class FloatingButtonUI:
    """Top-center floating pill with animated state transitions."""

    def __init__(self, app: "DictationApp"):
        self.app = app
        self.root = tk.Tk()
        self.root.title("WisprFlow Lite")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.94)
        self.root.configure(bg="#0b1322")

        self.width, self.height = 292, 62
        sw = self.root.winfo_screenwidth()
        x = (sw - self.width) // 2
        self.root.geometry(f"{self.width}x{self.height}+{x}+10")

        self.canvas = tk.Canvas(
            self.root,
            width=self.width,
            height=self.height,
            bg="#0b1322",
            highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True)

        self.state_styles = {
            "idle": {
                "base": "#1f6feb",
                "accent": "#4f8dff",
                "text": "#f2f7ff",
                "dot": "#dce9ff",
                "label": "Click to dictate",
            },
            "listening": {
                "base": "#cf2f43",
                "accent": "#f25f74",
                "text": "#fff5f7",
                "dot": "#ffe0e5",
                "label": "Listening...",
            },
            "processing": {
                "base": "#a86a10",
                "accent": "#dda03d",
                "text": "#fff9ed",
                "dot": "#fff1d2",
                "label": "Processing. Click target...",
            },
        }

        self._target_state = "idle"
        self._active_state = "idle"
        self._pulse_phase = 0.0
        self._shimmer_x = 0.0
        self._running = True

        idle = self.state_styles["idle"]
        self._base_rgb = self._hex_to_rgb(idle["base"])
        self._accent_rgb = self._hex_to_rgb(idle["accent"])
        self._text_rgb = self._hex_to_rgb(idle["text"])
        self._dot_rgb = self._hex_to_rgb(idle["dot"])
        self._label = idle["label"]

        self._draw_pill()
        self._animate()

        self._drag_start_mouse: tuple[int, int] | None = None
        self._drag_start_window: tuple[int, int] | None = None
        self._dragging = False

        self.canvas.bind("<ButtonPress-1>", self._on_left_press)
        self.canvas.bind("<B1-Motion>", self._on_left_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_left_release)
        self.canvas.bind("<Button-3>", self._show_menu)

        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="Start / Stop Listening", command=self.app.toggle_recording)
        self.menu.add_command(label="Settings", command=self.app.open_settings)
        self.menu.add_separator()
        self.menu.add_command(label="Quit", command=self.app.quit)

    def _rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        points = [
            x1 + r,
            y1,
            x2 - r,
            y1,
            x2,
            y1,
            x2,
            y1 + r,
            x2,
            y2 - r,
            x2,
            y2,
            x2 - r,
            y2,
            x1 + r,
            y2,
            x1,
            y2,
            x1,
            y2 - r,
            x1,
            y1 + r,
            x1,
            y1,
        ]
        return self.canvas.create_polygon(points, smooth=True, **kwargs)

    @staticmethod
    def _hex_to_rgb(color: str) -> tuple[int, int, int]:
        color = color.lstrip("#")
        return (int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16))

    @staticmethod
    def _rgb_to_hex(rgb: tuple[float, float, float]) -> str:
        r, g, b = (max(0, min(255, int(round(v)))) for v in rgb)
        return f"#{r:02x}{g:02x}{b:02x}"

    @staticmethod
    def _lerp_color(
        current: tuple[float, float, float],
        target: tuple[int, int, int],
        factor: float,
    ) -> tuple[float, float, float]:
        return tuple(c + (t - c) * factor for c, t in zip(current, target))

    @staticmethod
    def _is_close(a: tuple[float, float, float], b: tuple[int, int, int], threshold: float = 1.2) -> bool:
        return all(abs(x - y) <= threshold for x, y in zip(a, b))

    def _draw_pill(self):
        self.canvas.delete("all")

        base_hex = self._rgb_to_hex(self._base_rgb)
        accent_hex = self._rgb_to_hex(self._accent_rgb)
        text_hex = self._rgb_to_hex(self._text_rgb)
        dot_hex = self._rgb_to_hex(self._dot_rgb)

        self._rounded_rect(8, 10, self.width - 8, self.height - 4, 27, fill="#08101d", outline="")
        self._rounded_rect(6, 8, self.width - 6, self.height - 6, 27, fill="#101b31", outline="")
        self._rounded_rect(4, 6, self.width - 4, self.height - 8, 27, fill=base_hex, outline="")
        self._rounded_rect(5, 7, self.width - 5, 33, 22, fill=accent_hex, outline="")

        if self._active_state == "listening":
            pulse = 0.5 + 0.5 * math.sin(self._pulse_phase)
            ring_r = 13 + (pulse * 5.5)
            self.canvas.create_oval(
                35 - ring_r,
                31 - ring_r,
                35 + ring_r,
                31 + ring_r,
                outline=accent_hex,
                width=2,
            )
        elif self._active_state == "processing":
            shimmer_w = 64
            x1 = max(20, self._shimmer_x)
            x2 = min(self.width - 18, x1 + shimmer_w)
            self.canvas.create_line(x1, 14, x2, 14, fill="#ffd88d", width=2)

        self.canvas.create_oval(25, 21, 45, 41, fill=dot_hex, outline="")
        self.canvas.create_oval(31, 27, 39, 35, fill=base_hex, outline="")

        self.canvas.create_text(
            58,
            31,
            text=self._label,
            anchor="w",
            fill=text_hex,
            font=("Segoe UI Semibold", 10),
        )

    def set_state(self, state: str):
        if state not in self.state_styles:
            state = "idle"
        self._target_state = state
        self._label = self.state_styles[state]["label"]

    def _animate(self):
        if not self._running:
            return

        target = self.state_styles[self._target_state]
        target_base = self._hex_to_rgb(target["base"])
        target_accent = self._hex_to_rgb(target["accent"])
        target_text = self._hex_to_rgb(target["text"])
        target_dot = self._hex_to_rgb(target["dot"])

        self._base_rgb = self._lerp_color(self._base_rgb, target_base, 0.18)
        self._accent_rgb = self._lerp_color(self._accent_rgb, target_accent, 0.18)
        self._text_rgb = self._lerp_color(self._text_rgb, target_text, 0.22)
        self._dot_rgb = self._lerp_color(self._dot_rgb, target_dot, 0.22)

        self._pulse_phase += 0.24
        self._shimmer_x = (self._shimmer_x + 8) % max(140, self.width - 22)
        self._active_state = self._target_state
        self._draw_pill()

        if (
            self._is_close(self._base_rgb, target_base)
            and self._is_close(self._accent_rgb, target_accent)
            and self._is_close(self._text_rgb, target_text)
            and self._is_close(self._dot_rgb, target_dot)
        ):
            self._base_rgb = tuple(target_base)
            self._accent_rgb = tuple(target_accent)
            self._text_rgb = tuple(target_text)
            self._dot_rgb = tuple(target_dot)

        self.root.after(33, self._animate)

    def _on_left_press(self, event):
        self._drag_start_mouse = (event.x_root, event.y_root)
        self._drag_start_window = (self.root.winfo_x(), self.root.winfo_y())
        self._dragging = False

    def _on_left_drag(self, event):
        if not self._drag_start_mouse or not self._drag_start_window:
            return
        dx = event.x_root - self._drag_start_mouse[0]
        dy = event.y_root - self._drag_start_mouse[1]

        if abs(dx) > 4 or abs(dy) > 4:
            self._dragging = True

        nx = self._drag_start_window[0] + dx
        ny = self._drag_start_window[1] + dy
        self.root.geometry(f"+{nx}+{ny}")

    def _on_left_release(self, _event):
        # Treat as click if user didn't actually drag.
        if not self._dragging:
            self.app.toggle_recording()
        self._drag_start_mouse = None
        self._drag_start_window = None
        self._dragging = False

    def _show_menu(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)

    def run(self):
        self.root.mainloop()

    def close(self):
        try:
            self._running = False
            self.root.destroy()
        except Exception:
            pass


class DictationApp:
    def __init__(self):
        self.cfg = load_config()
        self.recorder = AudioRecorder(sample_rate=self.cfg["sample_rate"])
        self.transcriber = Transcriber(
            model_size=self.cfg["model_size"],
            device=self.cfg["device"],
            language=self.cfg.get("language", "auto"),
            quality_mode=self.cfg.get("quality_mode", "premium"),
        )
        self.translator = TranslationService()
        self.recording = False
        self.lock = threading.Lock()
        self.ui: FloatingButtonUI | None = None

        # Warm model in background for faster first dictation.
        threading.Thread(target=self._warmup_model, daemon=True).start()

    def _warmup_model(self):
        try:
            self.transcriber.warmup()
            logging.info("Whisper model warmed up")
        except Exception as exc:
            logging.exception("Warmup failed: %s", exc)

    def _set_ui_state(self, state: str):
        if self.ui:
            self.ui.root.after(0, lambda: self.ui.set_state(state))

    def open_settings(self):
        threading.Thread(target=SettingsWindow().run, daemon=True).start()

    def toggle_recording(self):
        with self.lock:
            if not self.recording:
                self.recording = True
                logging.info("Recording started")
                try:
                    self.recorder.start()
                    self._set_ui_state("listening")
                except Exception as exc:
                    self.recording = False
                    logging.exception("Failed to start recording: %s", exc)
                    self._set_ui_state("idle")
                return

            self.recording = False
            logging.info("Recording stopped")
            self._set_ui_state("processing")

        threading.Thread(target=self._process_recording, daemon=True).start()

    def _process_recording(self):
        cfg = load_config()
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        wav_path = TEMP_DIR / f"clip_{stamp}.wav"

        try:
            self.recorder.stop(wav_path)
            transcript = self.transcriber.transcribe(wav_path)
            source_text = transcript.text
            translated = self.translator.maybe_translate(
                source_text,
                mode=cfg.get("translation_mode", "auto"),
                detected_language=transcript.detected_language,
            )
            rewritten = rewrite_text(translated, cfg["rewrite_mode"])
            if (
                bool(cfg.get("include_original_hindi", False))
                and translated != source_text
                and source_text.strip()
            ):
                rewritten = f"{rewritten}\n{source_text.strip()}"

            insert_text(
                rewritten,
                mode=cfg["insert_mode"],
                click_at_current_mouse=bool(cfg.get("paste_to_clicked_target", True)),
                click_settle_ms=int(cfg.get("click_settle_ms", 180)),
                paste_retry_count=int(cfg.get("paste_retry_count", 3)),
            )
            logging.info(
                "Inserted text (%d chars) detected_language=%s prob=%s translation_mode=%s",
                len(rewritten),
                transcript.detected_language,
                transcript.language_probability,
                cfg.get("translation_mode", "auto"),
            )
        except Exception as exc:
            logging.exception("Processing failed: %s", exc)
        finally:
            self._set_ui_state("idle")

    def quit(self):
        logging.info("Quit requested")
        keyboard.clear_all_hotkeys()
        if self.ui:
            self.ui.close()

    def run(self):
        hotkey = self.cfg["hotkey"]
        settings_hotkey = self.cfg["settings_hotkey"]
        keyboard.add_hotkey(hotkey, self.toggle_recording)
        keyboard.add_hotkey(settings_hotkey, self.open_settings)
        logging.info("Hotkeys registered: record=%s settings=%s", hotkey, settings_hotkey)

        self.ui = FloatingButtonUI(self)
        self.ui.run()


if __name__ == "__main__":
    print("WisprFlow Lite running.")
    print("Top-center premium mic pill active.")
    print("Click once to start, click again to stop and paste.")
    DictationApp().run()
