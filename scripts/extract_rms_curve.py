#!/usr/bin/env python3
"""
Extract a deterministic 60 Hz RMS loudness curve (dB) and lip-sync mouth openness
from any WAV/MP3/MP4 narration track using ffmpeg raw PCM output (no extra deps).

Formula (from 2D Animation Guide):
  mouth_open = clamp((dB + 29) / 13, 0, 1) ** 1.2
"""
import argparse
import json
import math
import struct
import subprocess
from pathlib import Path


def extract_rms(audio_path: Path, hz: int = 60, sample_rate: int = 16000) -> dict:
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(audio_path),
        "-ac", "1", "-ar", str(sample_rate), "-f", "s16le", "-",
    ]
    raw = subprocess.check_output(cmd)
    samples_per_bin = max(1, sample_rate // hz)
    total_samples = len(raw) // 2
    values: list[dict] = []

    for start in range(0, total_samples, samples_per_bin):
        end = min(total_samples, start + samples_per_bin)
        count = end - start
        if count <= 0:
            break
        chunk = struct.unpack_from(f"<{count}h", raw, start * 2)
        mean_sq = sum((s / 32768.0) ** 2 for s in chunk) / count
        rms = math.sqrt(mean_sq)
        db = 20.0 * math.log10(max(rms, 1e-6))
        norm = max(0.0, min(1.0, (db + 29.0) / 13.0))
        openness = norm ** 1.2
        values.append({
            "t": round(start / sample_rate, 4),
            "db": round(db, 2),
            "open": round(openness, 3),
        })

    return {
        "hz": hz,
        "duration_s": round(total_samples / sample_rate, 3),
        "frames": values,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("audio", help="Input audio/video file (WAV, MP3, MP4)")
    ap.add_argument("--out", required=True, help="Output JSON path (e.g. rms_curve.json)")
    ap.add_argument("--hz", type=int, default=60, help="Curve sampling rate (default: 60)")
    args = ap.parse_args()

    result = extract_rms(Path(args.audio), hz=args.hz)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result), encoding="utf-8")
    print(f"RMS curve written: {len(result['frames'])} samples ({result['duration_s']}s @ {args.hz} Hz) -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
