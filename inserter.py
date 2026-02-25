from __future__ import annotations

import time

import keyboard
import pyautogui
import pyperclip


def insert_text(text: str, mode: str = "paste") -> None:
    if not text:
        return

    # Tiny delay to avoid colliding with key-up from the global hotkey.
    time.sleep(0.08)

    if mode == "type":
        keyboard.write(text)
        return

    # Default: paste
    pyperclip.copy(text)
    try:
        pyautogui.hotkey("ctrl", "v")
    except Exception:
        # Fallback to keyboard library if pyautogui fails on a target app
        keyboard.press_and_release("ctrl+v")
