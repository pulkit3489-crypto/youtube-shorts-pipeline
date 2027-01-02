#!/usr/bin/env python3
"""
Verify rendered audio loudness against master-animated-shorts targets:
  - Integrated loudness: ~ -14 LUFS (acceptable window: -15.5 to -12.5 LUFS)
  - True peak: <= -1.0 dBTP
Uses ffmpeg ebur128 filter.
"""
import argparse
import re
import subprocess
import sys


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("media_file", help="Path to MP4 or WAV file")
    ap.add_argument("--target", type=float, default=-14.0)
    ap.add_argument("--tol", type=float, default=1.5)
    ap.add_argument("--max-tp", type=float, default=-1.0)
    args = ap.parse_args()

    cmd = [
        "ffmpeg", "-hide_banner", "-nostats", "-i", args.media_file,
        "-filter_complex", "ebur128=peak=true", "-f", "null", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    m_i = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", proc.stderr)
    m_tp = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", proc.stderr)
    if not m_i:
        print("Could not parse integrated LUFS from ffmpeg output.", file=sys.stderr)
        return 2

    lufs = float(m_i[-1])
    tp = float(m_tp[-1]) if m_tp else None
    print(f"Integrated loudness: {lufs:.2f} LUFS (target {args.target:.1f} +/- {args.tol:.1f})")
    if tp is not None:
        print(f"True peak:           {tp:.2f} dBFS (limit <= {args.max_tp:.1f})")

    ok = abs(lufs - args.target) <= args.tol and (tp is None or tp <= args.max_tp)
    if not ok:
        print("FAIL: loudness outside target range.", file=sys.stderr)
        return 1
    print("PASS: loudness within target range.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
