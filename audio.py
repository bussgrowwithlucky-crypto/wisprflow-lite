from __future__ import annotations

import queue
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

import numpy as np
import sounddevice as sd
import soundfile as sf


@dataclass
class AudioRecorder:
    sample_rate: int = 16000
    channels: int = 1
    _frames: List[np.ndarray] = field(default_factory=list)
    _stream: sd.InputStream | None = None
    _lock: threading.Lock = field(default_factory=threading.Lock)
    _running: bool = False
    _errors: queue.Queue = field(default_factory=queue.Queue)

    def _callback(self, indata, frames, time, status):
        if status:
            self._errors.put(str(status))
        with self._lock:
            if self._running:
                self._frames.append(indata.copy())

    def start(self):
        with self._lock:
            if self._running:
                return
            self._frames = []
            self._running = True
        self._stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            callback=self._callback,
            dtype="float32",
        )
        self._stream.start()

    def stop(self, wav_path: Path) -> Path:
        with self._lock:
            self._running = False
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        if not self._frames:
            raise RuntimeError("No audio captured")

        audio = np.concatenate(self._frames, axis=0)
        wav_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(wav_path), audio, self.sample_rate)
        return wav_path

    def has_errors(self) -> bool:
        return not self._errors.empty()

    def pop_error(self) -> str | None:
        if self._errors.empty():
            return None
        return self._errors.get_nowait()
