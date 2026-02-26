from __future__ import annotations

import json
import logging
import os
import re
from typing import List

import requests


class ImportanceSummarizer:
    def __init__(self):
        self.base_url = os.getenv("NVIDIA_API_BASE", "https://integrate.api.nvidia.com/v1")
        self.api_key = os.getenv("MINIMAX_API_KEY") or os.getenv("NVIDIA_API_KEY")

    @staticmethod
    def _sentences(text: str) -> List[str]:
        return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]

    @staticmethod
    def _heuristic_important_only(text: str) -> str:
        sents = ImportanceSummarizer._sentences(text)
        if len(sents) <= 2:
            return text

        keep = []
        strong = re.compile(r"\b(important|must|need|should|deadline|date|time|tomorrow|today|risk|issue|problem|action|step|decide|decision|money|cost|price|ship|launch|urgent)\b", re.I)
        for s in sents:
            score = 0
            if strong.search(s):
                score += 4
            if re.search(r"\d", s):
                score += 2
            if len(s.split()) >= 8:
                score += 1
            keep.append((score, s))

        keep_sorted = sorted(keep, key=lambda x: x[0], reverse=True)
        picked = [s for sc, s in keep_sorted[: min(6, len(keep_sorted))] if sc > 0]
        if not picked:
            picked = [s for _, s in keep_sorted[:3]]

        ordered = [s for s in sents if s in picked]
        out = " ".join(ordered).strip()
        return out if out else text

    def _call_minimax(self, text: str, model: str) -> str | None:
        if not self.api_key:
            return None

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "temperature": 0.2,
            "max_tokens": 700,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You convert long voice dictation into professional important-only notes. "
                        "Keep only critical details, decisions, tasks, numbers, names, dates and deadlines. "
                        "Remove filler and repetition. Keep meaning exact."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        "Summarize the following dictation into important points only. "
                        "If it contains steps, output concise bullet points.\n\n" + text
                    ),
                },
            ],
        }

        try:
            r = requests.post(url, headers=headers, data=json.dumps(payload), timeout=30)
            r.raise_for_status()
            data = r.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            return content or None
        except Exception as exc:
            logging.warning("MiniMax summarization failed, falling back: %s", exc)
            return None

    def summarize_if_needed(self, text: str, cfg: dict) -> str:
        mode = (cfg.get("long_dictation_mode", "important") or "important").lower()
        model = cfg.get("minimax_model", "moonshotai/kimi-k2.5")

        if mode == "off":
            return text

        # IMPORTANT MODE: always extract important points (no direct full paste).
        ai = self._call_minimax(text, model=model)
        if ai:
            return ai

        return self._heuristic_important_only(text)
