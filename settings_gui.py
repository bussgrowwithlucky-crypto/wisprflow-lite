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
        root.geometry("420x280")

        hotkey_var = tk.StringVar(value=self.cfg["hotkey"])
        settings_hotkey_var = tk.StringVar(value=self.cfg["settings_hotkey"])
        model_var = tk.StringVar(value=self.cfg["model_size"])
        rewrite_var = tk.StringVar(value=self.cfg["rewrite_mode"])
        insert_var = tk.StringVar(value=self.cfg["insert_mode"])

        pad = {"padx": 10, "pady": 6}

        ttk.Label(root, text="Dictation Hotkey").grid(row=0, column=0, sticky="w", **pad)
        ttk.Entry(root, textvariable=hotkey_var, width=30).grid(row=0, column=1, **pad)

        ttk.Label(root, text="Settings Hotkey").grid(row=1, column=0, sticky="w", **pad)
        ttk.Entry(root, textvariable=settings_hotkey_var, width=30).grid(row=1, column=1, **pad)

        ttk.Label(root, text="Whisper Model").grid(row=2, column=0, sticky="w", **pad)
        ttk.Combobox(root, textvariable=model_var, values=["tiny", "base", "small", "medium"], state="readonly").grid(row=2, column=1, **pad)

        ttk.Label(root, text="Rewrite Mode").grid(row=3, column=0, sticky="w", **pad)
        ttk.Combobox(root, textvariable=rewrite_var, values=["raw", "concise", "professional"], state="readonly").grid(row=3, column=1, **pad)

        ttk.Label(root, text="Insert Mode").grid(row=4, column=0, sticky="w", **pad)
        ttk.Combobox(root, textvariable=insert_var, values=["paste", "type"], state="readonly").grid(row=4, column=1, **pad)

        status = tk.StringVar(value="")

        def save_and_close():
            self.cfg["hotkey"] = hotkey_var.get().strip()
            self.cfg["settings_hotkey"] = settings_hotkey_var.get().strip()
            self.cfg["model_size"] = model_var.get().strip()
            self.cfg["rewrite_mode"] = rewrite_var.get().strip()
            self.cfg["insert_mode"] = insert_var.get().strip()
            save_config(self.cfg)
            status.set("Saved. Restart app to apply hotkey/model changes.")

        ttk.Button(root, text="Save", command=save_and_close).grid(row=5, column=1, sticky="e", **pad)
        ttk.Label(root, textvariable=status, foreground="#2e7d32").grid(row=6, column=0, columnspan=2, sticky="w", **pad)

        root.mainloop()


if __name__ == "__main__":
    SettingsWindow().run()
