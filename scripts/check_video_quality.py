#!/usr/bin/env python3
"""Strict pre-upload sanity checks for the rendered vertical Short."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def run(command: list[str]) -> str:
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return result.stdout + result.stderr


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("video")
    args = parser.parse_args()
    path = Path(args.video)
    if not path.is_file() or path.stat().st_size < 100 * 1024:
        raise SystemExit(f"FAIL: output is missing or too small: {path}")

    raw = run([
        "ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,width,height,avg_frame_rate:format=duration,size",
        "-of", "json", str(path),
    ])
    probe = json.loads(raw)
    streams = probe.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not video:
        raise SystemExit("FAIL: no video stream found")
    if not audio:
        raise SystemExit("FAIL: no audio stream found; refusing silent upload")
    width, height = int(video.get("width", 0)), int(video.get("height", 0))
    if (width, height) != (1080, 1920):
        raise SystemExit(f"FAIL: expected 1080x1920 vertical output, got {width}x{height}")
    try:
        fps = float(Fraction(video.get("avg_frame_rate", "0/1")))
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    if not 29.5 <= fps <= 30.5:
        raise SystemExit(f"FAIL: expected 30fps output, got {fps:.3f}fps")
    duration = float(probe.get("format", {}).get("duration", 0))
    if not 8 <= duration <= 130:
        raise SystemExit(f"FAIL: implausible Short duration: {duration:.2f}s")

    audio_log = run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"])
    match = re.search(r"max_volume:\s*(-?inf|-?\d+(?:\.\d+)?)\s*dB", audio_log)
    if not match or match.group(1) in ("-inf", "inf"):
        raise SystemExit("FAIL: audio is silent or peak level could not be measured")
    peak = float(match.group(1))
    if peak > -0.1:
        raise SystemExit(f"FAIL: audio is clipping (peak {peak:.2f}dB)")
    if peak < -36:
        raise SystemExit(f"FAIL: audio peak is too quiet ({peak:.2f}dB)")

    print(
        f"PASS: {width}x{height} at {fps:.2f}fps, {duration:.2f}s, "
        f"audio present, peak {peak:.2f}dB, {path.stat().st_size} bytes"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or "").strip()
        print(f"FAIL: media inspection command failed: {detail[-1200:]}", file=sys.stderr)
        raise SystemExit(1)
