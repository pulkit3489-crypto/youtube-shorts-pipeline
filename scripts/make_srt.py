#!/usr/bin/env python3
"""
Convert src/words.json ([{w, s, e}, ...]) into a clean SRT closed-caption file
for YouTube Data API captions.insert.
"""
import argparse
import json
from pathlib import Path


def fmt_ts(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(words: list[dict], chunk_size: int = 4) -> str:
    lines = []
    idx = 1
    for i in range(0, len(words), chunk_size):
        grp = words[i : i + chunk_size]
        start = float(grp[0]["s"])
        end = float(grp[-1]["e"])
        if end <= start:
            end = start + 0.3
        text = " ".join(w["w"].strip() for w in grp).strip()
        if not text:
            continue
        lines.append(f"{idx}\n{fmt_ts(start)} --> {fmt_ts(end)}\n{text}\n")
        idx += 1
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("words_json", help="Path to words.json")
    ap.add_argument("out_srt", help="Output .srt file path")
    ap.add_argument("--chunk", type=int, default=4, help="Words per SRT cue (default: 4)")
    args = ap.parse_args()

    words = json.loads(Path(args.words_json).read_text(encoding="utf-8"))
    srt = build_srt(words, chunk_size=args.chunk)
    Path(args.out_srt).write_text(srt, encoding="utf-8")
    print(f"Wrote {args.out_srt} ({len(words)} words)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
