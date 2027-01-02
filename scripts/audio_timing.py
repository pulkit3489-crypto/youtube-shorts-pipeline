"""Small standard-library helpers for aligning directed narration to spoken words."""
from __future__ import annotations

import re


def _norm(token: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", token.lower())


def parse_directed_segments(directed_text: str, plain_text: str) -> list[tuple[str, float]]:
    """Extract the single authored silence beat while keeping spoken words identical to narration_plain."""
    pause_pattern = re.compile(r"\[pause\s+([0-9]+(?:\.[0-9]+)?)s\]", re.IGNORECASE)
    matches = list(pause_pattern.finditer(directed_text or ""))
    if len(matches) != 1 or abs(float(matches[0].group(1)) - 0.4) > 0.001:
        return []
    raw_parts = pause_pattern.split(directed_text, maxsplit=1)
    if len(raw_parts) != 3:
        return []
    clean_parts = [
        re.sub(r"\[[^\]]+\]", " ", part).strip()
        for part in (raw_parts[0], raw_parts[2])
    ]
    clean_parts = [re.sub(r"\s+", " ", part) for part in clean_parts]
    if not all(clean_parts):
        return []
    plain_tokens = [_norm(token) for token in plain_text.split() if _norm(token)]
    directed_tokens = [_norm(token) for part in clean_parts for token in part.split() if _norm(token)]
    if plain_tokens != directed_tokens:
        return []
    return [(clean_parts[0], 0.4), (clean_parts[1], 0.0)]


def fallback_directed_segments(plain_text: str) -> list[tuple[str, float]]:
    """Create a deterministic 0.4s pause split without changing any narration words."""
    text = re.sub(r"\s+", " ", (plain_text or "").strip())
    if not text:
        return []

    # Prefer a sentence boundary nearest the midpoint to keep the pause natural.
    sentences = re.split(r"(?<=[.!?])\s+", text)
    if len(sentences) > 1:
        total_words = len(text.split())
        running = 0
        candidates = []
        for index in range(1, len(sentences)):
            running += len(sentences[index - 1].split())
            if running and running < total_words:
                candidates.append((abs(total_words / 2 - running), index))
        if candidates:
            _, split_at = min(candidates)
            left = " ".join(sentences[:split_at]).strip()
            right = " ".join(sentences[split_at:]).strip()
            if left and right:
                return [(left, 0.4), (right, 0.0)]

    # A single long sentence still gets an exact pause at the nearest word midpoint.
    words = text.split()
    if len(words) < 2:
        return []
    midpoint = max(1, min(len(words) - 1, len(words) // 2))
    return [(" ".join(words[:midpoint]), 0.4), (" ".join(words[midpoint:]), 0.0)]
