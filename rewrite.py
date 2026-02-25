from __future__ import annotations

import re


def rewrite_text(text: str, mode: str) -> str:
    if not text:
        return text

    cleaned = re.sub(r"\s+", " ", text).strip()

    if mode == "raw":
        return cleaned

    if mode == "concise":
        concise = cleaned
        concise = re.sub(r"\b(um+|uh+|like|you know)\b", "", concise, flags=re.I)
        concise = re.sub(r"\s+", " ", concise).strip(" ,")
        return concise[:1].upper() + concise[1:] if concise else ""

    if mode == "professional":
        pro = cleaned
        pro = pro.replace(" gonna ", " going to ").replace(" wanna ", " want to ")
        pro = re.sub(r"\bi\b", "I", pro)
        pro = re.sub(r"\s+", " ", pro).strip()
        if pro and pro[-1] not in ".!?":
            pro += "."
        return pro[:1].upper() + pro[1:]

    return cleaned
