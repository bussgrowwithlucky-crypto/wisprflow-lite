from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from config import load_config, save_config


class SettingsWindow:
    def __init__(self):
        self.cfg = load_config()

    def run(self):
        root = tk.Tk()
        root.title("WisprFlow Lite Settings")
        root.geometry("560x500")
        root.configure(bg="#0f172a")

        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TLabel", background="#0f172a", foreground="#dbe7ff")
        style.configure("TCheckbutton", background="#0f172a", foreground="#dbe7ff")
        style.configure("TButton", padding=6)

        hotkey_var = tk.StringVar(value=self.cfg["hotkey"])
        settings_hotkey_var = tk.StringVar(value=self.cfg["settings_hotkey"])
        model_var = tk.StringVar(value=self.cfg["model_size"])
        lang_var = tk.StringVar(value=self.cfg.get("language", "auto"))
        quality_var = tk.StringVar(value=self.cfg.get("quality_mode", "premium"))
        translation_var = tk.StringVar(value=self.cfg.get("translation_mode", "auto"))
        include_hindi_var = tk.BooleanVar(value=bool(self.cfg.get("include_original_hindi", False)))
        long_mode_var = tk.StringVar(value=self.cfg.get("long_dictation_mode", "important"))
        long_min_words_var = tk.StringVar(value=str(self.cfg.get("long_dictation_min_words", 90)))
        rewrite_var = tk.StringVar(value=self.cfg["rewrite_mode"])
        insert_var = tk.StringVar(value=self.cfg["insert_mode"])
        click_target_var = tk.BooleanVar(value=bool(self.cfg.get("paste_to_clicked_target", True)))
        settle_ms_var = tk.StringVar(value=str(self.cfg.get("click_settle_ms", 180)))
        paste_retry_var = tk.StringVar(value=str(self.cfg.get("paste_retry_count", 3)))

        pad = {"padx": 12, "pady": 7}

        ttk.Label(root, text="Dictation Hotkey").grid(row=0, column=0, sticky="w", **pad)
        ttk.Entry(root, textvariable=hotkey_var, width=30).grid(row=0, column=1, **pad)

        ttk.Label(root, text="Settings Hotkey").grid(row=1, column=0, sticky="w", **pad)
        ttk.Entry(root, textvariable=settings_hotkey_var, width=30).grid(row=1, column=1, **pad)

        ttk.Label(root, text="Whisper Model (accuracy)").grid(row=2, column=0, sticky="w", **pad)
        ttk.Combobox(
            root,
            textvariable=model_var,
            values=["tiny.en", "tiny", "base", "small", "medium"],
            state="readonly",
            width=27,
        ).grid(row=2, column=1, sticky="w", **pad)

        ttk.Label(root, text="Language").grid(row=3, column=0, sticky="w", **pad)
        ttk.Combobox(root, textvariable=lang_var, values=["auto", "en", "hi"], state="readonly", width=27).grid(
            row=3,
            column=1,
            sticky="w",
            **pad,
        )

        ttk.Label(root, text="Quality Preset").grid(row=4, column=0, sticky="w", **pad)
        ttk.Combobox(root, textvariable=quality_var, values=["premium", "fast"], state="readonly", width=27).grid(
            row=4,
            column=1,
            sticky="w",
            **pad,
        )

        ttk.Label(root, text="Translation").grid(row=5, column=0, sticky="w", **pad)
        ttk.Combobox(
            root,
            textvariable=translation_var,
            values=["off", "hi->en", "auto"],
            state="readonly",
            width=27,
        ).grid(row=5, column=1, sticky="w", **pad)

        ttk.Checkbutton(
            root,
            text="Include original Hindi with translated output",
            variable=include_hindi_var,
        ).grid(row=6, column=0, columnspan=2, sticky="w", padx=12)

        ttk.Label(root, text="Long Dictation Mode").grid(row=7, column=0, sticky="w", **pad)
        ttk.Combobox(
            root,
            textvariable=long_mode_var,
            values=["off", "important"],
            state="readonly",
            width=27,
        ).grid(row=7, column=1, sticky="w", **pad)

        ttk.Label(root, text="Long Dictation Min Words").grid(row=8, column=0, sticky="w", **pad)
        ttk.Entry(root, textvariable=long_min_words_var, width=12).grid(row=8, column=1, sticky="w", **pad)

        ttk.Label(root, text="Rewrite Mode").grid(row=9, column=0, sticky="w", **pad)
        ttk.Combobox(
            root,
            textvariable=rewrite_var,
            values=["raw", "concise", "professional"],
            state="readonly",
            width=27,
        ).grid(row=9, column=1, sticky="w", **pad)

        ttk.Label(root, text="Insert Mode").grid(row=10, column=0, sticky="w", **pad)
        ttk.Combobox(root, textvariable=insert_var, values=["paste", "type"], state="readonly", width=27).grid(
            row=10,
            column=1,
            sticky="w",
            **pad,
        )

        ttk.Checkbutton(
            root,
            text="Paste to clicked target after processing",
            variable=click_target_var,
        ).grid(row=11, column=0, columnspan=2, sticky="w", padx=12)

        ttk.Label(root, text="Click settle (ms)").grid(row=12, column=0, sticky="w", **pad)
        ttk.Entry(root, textvariable=settle_ms_var, width=12).grid(row=12, column=1, sticky="w", **pad)

        ttk.Label(root, text="Paste retries").grid(row=13, column=0, sticky="w", **pad)
        ttk.Entry(root, textvariable=paste_retry_var, width=12).grid(row=13, column=1, sticky="w", **pad)

        note = (
            "Long dictation mode uses MiniMax when API key is present (MINIMAX_API_KEY/NVIDIA_API_KEY); "
            "otherwise it falls back to local important-point extraction."
        )
        ttk.Label(root, text=note, foreground="#9fb3d9", wraplength=520).grid(
            row=14,
            column=0,
            columnspan=2,
            sticky="w",
            padx=12,
            pady=12,
        )

        status = tk.StringVar(value="")

        def save_and_close():
            self.cfg["hotkey"] = hotkey_var.get().strip()
            self.cfg["settings_hotkey"] = settings_hotkey_var.get().strip()
            self.cfg["model_size"] = model_var.get().strip()
            self.cfg["language"] = lang_var.get().strip()
            self.cfg["quality_mode"] = quality_var.get().strip()
            self.cfg["translation_mode"] = translation_var.get().strip()
            self.cfg["include_original_hindi"] = bool(include_hindi_var.get())
            self.cfg["long_dictation_mode"] = long_mode_var.get().strip()
            try:
                self.cfg["long_dictation_min_words"] = max(30, min(400, int(long_min_words_var.get().strip())))
            except Exception:
                self.cfg["long_dictation_min_words"] = 90
            self.cfg["rewrite_mode"] = rewrite_var.get().strip()
            self.cfg["insert_mode"] = insert_var.get().strip()
            self.cfg["paste_to_clicked_target"] = bool(click_target_var.get())

            try:
                self.cfg["click_settle_ms"] = max(40, min(1500, int(settle_ms_var.get().strip())))
            except Exception:
                self.cfg["click_settle_ms"] = 180

            try:
                self.cfg["paste_retry_count"] = max(1, min(8, int(paste_retry_var.get().strip())))
            except Exception:
                self.cfg["paste_retry_count"] = 3

            save_config(self.cfg)
            status.set("Saved. Restart app to apply model/quality/language changes.")

        ttk.Button(root, text="Save", command=save_and_close).grid(row=15, column=1, sticky="e", padx=12, pady=8)
        ttk.Label(root, textvariable=status, foreground="#6fe58a", background="#0f172a").grid(
            row=16,
            column=0,
            columnspan=2,
            sticky="w",
            padx=12,
        )

        root.mainloop()


if __name__ == "__main__":
    SettingsWindow().run()
