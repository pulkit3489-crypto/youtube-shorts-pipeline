#!/usr/bin/env python3
"""Render an optional Manim insert for later use by the Remotion composition."""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene", required=True, help="Python file containing a Manim Scene")
    parser.add_argument("--class-name", required=True, help="Manim Scene class to render")
    parser.add_argument("--output", required=True, help="Final MP4 path")
    args = parser.parse_args()

    scene_file = Path(args.scene).resolve()
    output = Path(args.output).resolve()
    if not scene_file.is_file():
        parser.error(f"Scene file does not exist: {scene_file}")
    output.parent.mkdir(parents=True, exist_ok=True)
    media_dir = output.parent / "_manim_media"
    media_dir.mkdir(parents=True, exist_ok=True)

    command = [
        sys.executable, "-m", "manim", "render",
        "--media_dir", str(media_dir),
        "--format", "mp4",
        "--output_file", output.stem,
        str(scene_file), args.class_name,
    ]
    print("Running:", " ".join(command), flush=True)
    subprocess.run(command, check=True)

    candidates = sorted(media_dir.rglob(f"{output.stem}.mp4"),
                        key=lambda path: path.stat().st_mtime, reverse=True)
    if not candidates:
        raise RuntimeError("Manim completed but the expected MP4 was not found")
    shutil.copy2(candidates[0], output)
    print(f"Manim asset ready: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
