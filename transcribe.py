from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from faster_whisper import WhisperModel


@dataclass
class TranscriptResult:
    text: str
    detected_language: str | None = None
    language_probability: float | None = None


class Transcriber:
    def __init__(
        self,
        model_size: str = "base",
        device: str = "auto",
        language: str = "auto",
        quality_mode: str = "premium",
    ):
        self.model_size = model_size
        self.device = device
        self.language = language
        self.quality_mode = quality_mode
        self._model: Optional[WhisperModel] = None

    def _ensure_model(self):
        if self._model is None:
            cpu_threads = max(1, (os.cpu_count() or 4) - 1)
            self._model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type="int8",
                cpu_threads=cpu_threads,
                num_workers=1,
            )

    def warmup(self):
        self._ensure_model()

    def transcribe(self, audio_file: Path) -> TranscriptResult:
        self._ensure_model()
        lang = None if self.language == "auto" else self.language

        if self.quality_mode == "premium":
            segments, info = self._model.transcribe(
                str(audio_file),
                language=lang,
                task="transcribe",
                beam_size=5,
                best_of=5,
                vad_filter=True,
                condition_on_previous_text=True,
                temperature=0,
                without_timestamps=True,
                word_timestamps=False,
            )
        else:
            segments, info = self._model.transcribe(
                str(audio_file),
                language=lang,
                task="transcribe",
                beam_size=1,
                best_of=1,
                vad_filter=False,
                condition_on_previous_text=False,
                temperature=0,
                without_timestamps=True,
                word_timestamps=False,
            )

        text = " ".join(seg.text.strip() for seg in segments).strip()
        return TranscriptResult(
            text=text,
            detected_language=getattr(info, "language", None),
            language_probability=getattr(info, "language_probability", None),
        )
