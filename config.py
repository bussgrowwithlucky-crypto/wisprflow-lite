import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config.json"

DEFAULT_CONFIG = {
    "hotkey": "ctrl+alt+space",
    "settings_hotkey": "ctrl+alt+s",
    "model_size": "small",
    "device": "auto",
    "language": "auto",
    "quality_mode": "premium",
    "translation_mode": "auto",
    "include_original_hindi": False,
    "long_dictation_mode": "important",
    "long_dictation_min_words": 1,
    "minimax_model": "moonshotai/kimi-k2.5",
    "rewrite_mode": "professional",
    "insert_mode": "paste",
    "paste_to_clicked_target": True,
    "click_settle_ms": 180,
    "paste_retry_count": 3,
    "sample_rate": 16000,
}


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        cfg = DEFAULT_CONFIG.copy()
        cfg.update(data)
        return cfg
    except Exception:
        return DEFAULT_CONFIG.copy()


def save_config(cfg: dict) -> None:
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
