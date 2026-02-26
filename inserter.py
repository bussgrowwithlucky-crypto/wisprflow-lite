from __future__ import annotations

import time
from contextlib import suppress

import keyboard
import pyautogui
import pyperclip


def _send_paste_shortcut() -> bool:
    try:
        pyautogui.hotkey("ctrl", "v")
        return True
    except Exception:
        pass

    for combo in ("ctrl+v", "shift+insert"):
        try:
            keyboard.press_and_release(combo)
            return True
        except Exception:
            continue
    return False


def insert_text(
    text: str,
    mode: str = "paste",
    click_at_current_mouse: bool = False,
    click_settle_ms: int = 140,
    paste_retry_count: int = 3,
) -> None:
    if not text:
        return

    # Tiny delay to avoid colliding with key-up from the global hotkey.
    time.sleep(0.08)

    if click_at_current_mouse:
        try:
            x, y = pyautogui.position()
            pyautogui.click(x=x, y=y)
            time.sleep(max(0.03, click_settle_ms / 1000))
        except Exception:
            pass

    if mode == "type":
        keyboard.write(text)
        return

    # Default: paste with retries and clipboard restore.
    old_clipboard = None
    with suppress(Exception):
        old_clipboard = pyperclip.paste()

    pyperclip.copy(text)
    attempts = max(1, int(paste_retry_count))
    for _ in range(attempts):
        _send_paste_shortcut()
        time.sleep(0.07)

    if old_clipboard is not None:
        with suppress(Exception):
            time.sleep(0.12)
            pyperclip.copy(old_clipboard)
