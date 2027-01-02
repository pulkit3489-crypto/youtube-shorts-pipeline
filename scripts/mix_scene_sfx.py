#!/usr/bin/env python3
"""Add restrained, deterministic procedural foley to the episode's existing voice/music mix."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any


def _seconds(value: Any) -> float | None:
    text = str(value or "").strip()
    clock = re.search(r"(\d{1,2}):(\d{2}(?:\.\d+)?)", text)
    if clock:
        return int(clock.group(1)) * 60 + float(clock.group(2))
    numbers = re.findall(r"\d+(?:\.\d+)?", text)
    return float(numbers[0]) if numbers else None


def _shot_range(shot: dict, index: int, count: int, total: float) -> tuple[float, float]:
    stamp = str(shot.get("timestamp") or "")
    parts = re.split(r"\s*[-–—]\s*", stamp, maxsplit=1)
    start = _seconds(parts[0]) if parts else None
    end = _seconds(parts[1]) if len(parts) > 1 else None
    if start is None:
        start = total * index / max(1, count)
    if end is None or end <= start:
        end = total * (index + 1) / max(1, count)
    return max(0.0, min(total, start)), max(0.0, min(total, end))


def _kind(cue: str) -> str | None:
    value = cue.lower()
    if any(x in value for x in ("click", "tick", "snap", "key turn", "lock")):
        return "click"
    if any(x in value for x in ("metal", "clang", "clank", "chain", "gear", "bolt")):
        return "metal"
    if any(x in value for x in ("splash", "water", "wave", "drip")):
        return "splash"
    if any(x in value for x in ("whoosh", "rush", "wind", "air", "swish")):
        return "whoosh"
    if any(x in value for x in ("creak", "wood", "door", "hinge", "strain")):
        return "creak"
    if any(x in value for x in ("impact", "hit", "thud", "crash", "break", "clatter", "slam", "drop")):
        return "impact"
    return None


def _in_silence(time_s: float, words: list[dict]) -> bool:
    for before, after in zip(words, words[1:]):
        gap = float(after.get("s", 0)) - float(before.get("e", 0))
        if 0.30 <= gap <= 0.55:
            if float(before.get("e", 0)) <= time_s <= float(after.get("s", 0)):
                return True
    return False


def build_events(episode: dict, duration: float, words: list[dict]) -> list[dict]:
    shots = episode.get("shots") if isinstance(episode.get("shots"), list) else []
    events: list[dict] = []
    for index, shot in enumerate(shots):
        if not isinstance(shot, dict):
            continue
        start, end = _shot_range(shot, index, len(shots), duration)
        span = max(0.2, end - start)
        sound = shot.get("sound_design") if isinstance(shot.get("sound_design"), dict) else {}
        foley = sound.get("foley") if isinstance(sound.get("foley"), list) else []
        impacts = sound.get("impact_sfx") if isinstance(sound.get("impact_sfx"), list) else []
        beats = shot.get("animation", {}).get("beats", []) if isinstance(shot.get("animation"), dict) else []
        beat_cues = [b.get("sound_cue", "") for b in beats if isinstance(b, dict)]
        candidates = [
            (foley[0] if foley else (beat_cues[0] if beat_cues else ""), start + span * 0.28, 0.42),
            (impacts[0] if impacts else (beat_cues[-1] if beat_cues else ""), start + span * 0.76, 0.62),
        ]
        for cue, at, gain in candidates:
            kind = _kind(str(cue or ""))
            if kind and at < duration - 0.08 and not _in_silence(at, words):
                events.append({"kind": kind, "time": round(max(0.0, at), 3), "gain": gain, "cue": str(cue)[:100]})
    return events[:12]


def _render_effect(kind: str, output: Path) -> None:
    common = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    if kind == "click":
        source = "sine=frequency=1750:sample_rate=48000:duration=0.085"
        filters = "highpass=f=850,volume=0.20,afade=t=out:st=0.025:d=0.06"
        subprocess.run(common + ["-f", "lavfi", "-i", source, "-af", filters, "-ar", "48000", "-ac", "2", str(output)], check=True)
    elif kind == "metal":
        subprocess.run(common + [
            "-f", "lavfi", "-i", "sine=frequency=880:sample_rate=48000:duration=0.28",
            "-f", "lavfi", "-i", "sine=frequency=1320:sample_rate=48000:duration=0.28",
            "-filter_complex",
            "[0:a]volume=0.12,afade=t=out:st=0.08:d=0.20[a];[1:a]volume=0.07,afade=t=out:st=0.04:d=0.24[b];[a][b]amix=inputs=2:normalize=0,highpass=f=250[out]",
            "-map", "[out]", "-ar", "48000", "-ac", "2", str(output),
        ], check=True)
    elif kind in ("whoosh", "splash"):
        high = 650 if kind == "whoosh" else 250
        low = 6200 if kind == "whoosh" else 4200
        subprocess.run(common + [
            "-f", "lavfi", "-i", "anoisesrc=color=white:sample_rate=48000:duration=0.34",
            "-af", f"highpass=f={high},lowpass=f={low},volume=0.13,afade=t=in:st=0:d=0.04,afade=t=out:st=0.12:d=0.22",
            "-ar", "48000", "-ac", "2", str(output),
        ], check=True)
    elif kind == "creak":
        subprocess.run(common + [
            "-f", "lavfi", "-i", "sine=frequency=145:sample_rate=48000:duration=0.32",
            "-af", "tremolo=f=7:d=0.55,lowpass=f=850,volume=0.15,afade=t=in:st=0:d=0.04,afade=t=out:st=0.18:d=0.14",
            "-ar", "48000", "-ac", "2", str(output),
        ], check=True)
    else:
        subprocess.run(common + [
            "-f", "lavfi", "-i", "sine=frequency=72:sample_rate=48000:duration=0.24",
            "-f", "lavfi", "-i", "anoisesrc=color=white:sample_rate=48000:duration=0.24",
            "-filter_complex",
            "[0:a]lowpass=f=150,volume=0.25,afade=t=out:st=0.06:d=0.18[a];[1:a]highpass=f=700,lowpass=f=5000,volume=0.08,afade=t=out:st=0.02:d=0.22[b];[a][b]amix=inputs=2:normalize=0[out]",
            "-map", "[out]", "-ar", "48000", "-ac", "2", str(output),
        ], check=True)


def mix_effects(base: Path, output: Path, events: list[dict]) -> None:
    if not events:
        shutil.copy2(base, output)
        return
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        command = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(base)]
        filters = []
        labels = []
        for index, event in enumerate(events):
            effect = root / f"fx_{index:02d}.wav"
            _render_effect(event["kind"], effect)
            command += ["-i", str(effect)]
            delay = int(float(event["time"]) * 1000)
            gain = float(event["gain"])
            filters.append(f"[{index + 1}:a]adelay={delay}|{delay},volume={gain:.2f}[fx{index}]")
            labels.append(f"[fx{index}]")
        graph = ";".join(filters)
        graph += f";[0:a]{''.join(labels)}amix=inputs={len(events) + 1}:duration=first:normalize=0,alimiter=limit=0.92,loudnorm=I=-14:TP=-1.5:LRA=7[out]"
        command += ["-filter_complex", graph, "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(output)]
        subprocess.run(command, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episode-json", required=True)
    parser.add_argument("--words-json", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    episode = json.loads(Path(args.episode_json).read_text(encoding="utf-8"))
    words = json.loads(Path(args.words_json).read_text(encoding="utf-8"))
    base = Path(args.input)
    output = Path(args.output)
    duration_raw = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(base)],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    duration = float(duration_raw)
    events = build_events(episode, duration, words if isinstance(words, list) else [])
    try:
        mix_effects(base, output, events)
    except Exception as exc:
        # Optional foley must never prevent a finished episode from rendering or publishing.
        shutil.copy2(base, output)
        print(f"WARN: Scene foley mix failed ({type(exc).__name__}: {exc}); preserving the clean voice/music mix.")
    else:
        print(f"Scene foley: {len(events)} restrained procedural cues over {duration:.2f}s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
