from __future__ import annotations

from pathlib import Path
from typing import Optional

from faster_whisper import WhisperModel


class Transcriber:
    def __init__(self, model_size: str = "small", device: str = "auto"):
        self.model_size = model_size
        self.device = device
        self._model: Optional[WhisperModel] = None

    def _ensure_model(self):
        if self._model is None:
            self._model = WhisperModel(self.model_size, device=self.device, compute_type="int8")

    def transcribe(self, audio_file: Path) -> str:
        self._ensure_model()
        segments, _info = self._model.transcribe(str(audio_file), beam_size=3, vad_filter=True)
        text = " ".join(seg.text.strip() for seg in segments).strip()
        return text
