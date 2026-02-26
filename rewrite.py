from __future__ import annotations

import re
from typing import List

FILLERS = r"\b(um+|uh+|hmm+|like|you know|actually|basically|sort of|kind of)\b"


def _clean_base(text: str) -> str:
    text = re.sub(FILLERS, "", text, flags=re.I)
    text = re.sub(r"\bgonna\b", "going to", text, flags=re.I)
    text = re.sub(r"\bwanna\b", "want to", text, flags=re.I)
    text = re.sub(r"\bkinda\b", "kind of", text, flags=re.I)
    text = re.sub(r"\bi\b", "I", text)
    text = re.sub(r"\s+", " ", text).strip(" ,")
    return text


def _sentence_case(text: str) -> str:
    if not text:
        return text
    parts = re.split(r"([.!?]\s+)", text)
    out = []
    for i, p in enumerate(parts):
        if i % 2 == 0:
            p = p.strip()
            if p:
                p = p[:1].upper() + p[1:]
            out.append(p)
        else:
            out.append(p)
    return "".join(out).strip()


def _split_sentences(text: str) -> List[str]:
    sents = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in sents if s.strip()]


def _looks_like_steps(text: str) -> bool:
    patterns = [
        r"\bfirst\b",
        r"\bsecond\b",
        r"\bthird\b",
        r"\bnext\b",
        r"\bthen\b",
        r"\bfinally\b",
        r"\bstep\s*\d+\b",
        r"\b\d+\)\b",
    ]
    hits = sum(1 for p in patterns if re.search(p, text, re.I))
    return hits >= 3


def _to_bullets(text: str) -> str:
    t = text
    t = re.sub(r"\b(first|second|third|next|then|finally|after that)\b", "|", t, flags=re.I)
    t = re.sub(r"\b(step\s*\d+|\d+[.)])\b", "|", t, flags=re.I)
    parts = re.split(r"\||(?<=[.;])\s+", t)
    items = []
    for p in parts:
        p = p.strip(" ,-.")
        if len(p.split()) < 3:
            continue
        p = _sentence_case(p)
        if p and p[-1] not in ".!?":
            p += "."
        items.append(f"- {p}")
    return "\n".join(items[:8])


def _compress_preserve_order(text: str) -> str:
    words = text.split()
    wc = len(words)
    if wc < 90:
        return text

    sents = _split_sentences(text)
    if len(sents) <= 2:
        return text

    # Keep order. Remove lowest-value sentences only.
    scored = []
    for i, s in enumerate(sents):
        sw = len(s.split())
        score = 0.0
        score += sw * 0.2
        if re.search(r"\b(must|need|should|important|because|if|then|risk|priority|deadline)\b", s, re.I):
            score += 5
        if re.search(r"\d", s):
            score += 2
        if sw <= 5:
            score -= 2
        scored.append((i, s, score, sw))

    target = int(wc * 0.6)  # approx 100 -> 60 words
    keep = set(i for i, _, _, _ in scored)
    current = wc

    # remove lowest score sentence first, but keep at least 2 sentences
    for i, s, score, sw in sorted(scored, key=lambda x: x[2]):
        if current <= target:
            break
        if len(keep) <= 2:
            break
        keep.remove(i)
        current -= sw

    out = " ".join(s for i, s, _, _ in scored if i in keep)
    out = re.sub(r"\s+", " ", out).strip()
    return out


def rewrite_text(text: str, mode: str) -> str:
    if not text:
        return text

    cleaned = re.sub(r"\s+", " ", text).strip()

    if mode == "raw":
        return cleaned

    if mode == "concise":
        concise = _clean_base(cleaned)
        concise = _compress_preserve_order(concise)
        concise = _sentence_case(concise)
        if concise and concise[-1] not in ".!?":
            concise += "."
        return concise

    if mode == "professional":
        pro = _clean_base(cleaned)

        if _looks_like_steps(pro):
            bullets = _to_bullets(pro)
            if bullets:
                return bullets

        pro = _compress_preserve_order(pro)
        pro = _sentence_case(pro)
        if pro and pro[-1] not in ".!?":
            pro += "."
        return pro

    return cleaned
