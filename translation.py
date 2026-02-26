from __future__ import annotations

import logging
import re

try:
    from deep_translator import GoogleTranslator
except Exception:  # pragma: no cover - optional dependency import safety
    GoogleTranslator = None

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")


class TranslationService:
    """Best-effort Hindi->English translation with graceful fallback."""

    def __init__(self):
        self._translator = None

    @staticmethod
    def _looks_hindi(text: str, detected_language: str | None) -> bool:
        if (detected_language or "").lower().startswith("hi"):
            return True
        return bool(DEVANAGARI_RE.search(text))

    def _get_translator(self):
        if GoogleTranslator is None:
            return None
        if self._translator is None:
            self._translator = GoogleTranslator(source="hi", target="en")
        return self._translator

    def maybe_translate(
        self,
        text: str,
        mode: str = "off",
        detected_language: str | None = None,
        include_original_hindi: bool = False,
    ) -> str:
        cleaned = (text or "").strip()
        if not cleaned:
            return cleaned

        mode = (mode or "off").strip().lower()
        if mode == "off":
            return cleaned

        looks_hindi = self._looks_hindi(cleaned, detected_language)
        if mode in {"hi->en", "auto"} and not looks_hindi:
            return cleaned
        if mode not in {"hi->en", "auto"}:
            return cleaned

        translator = self._get_translator()
        if translator is None:
            logging.warning("Hindi translation requested but deep-translator is unavailable.")
            return cleaned

        try:
            translated = (translator.translate(cleaned) or "").strip()
            if not translated:
                return cleaned
            if include_original_hindi and translated != cleaned:
                return f"{translated}\n{cleaned}"
            return translated
        except Exception as exc:
            logging.warning("Translation failed, using original text: %s", exc)
            return cleaned
