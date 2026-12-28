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
