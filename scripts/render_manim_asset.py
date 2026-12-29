#!/usr/bin/env python3
"""Render an optional 3b1b ManimGL insert for the Remotion pipeline."""
from __future__ import annotations

import argparse
import shutil
import subprocess
import time
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene", required=True, help="Python file containing a ManimGL Scene")
    parser.add_argument("--class-name", required=True, help="ManimGL Scene class to render")
    parser.add_argument("--output", required=True, help="Destination MP4 path")
    args = parser.parse_args()

    scene_file = Path(args.scene).resolve()
    output = Path(args.output).resolve()
    if not scene_file.is_file():
        parser.error(f"Scene file does not exist: {scene_file}")

    executable = shutil.which("manimgl")
    if executable is None:
        raise RuntimeError("ManimGL is not installed. Install manim/requirements.txt first.")

    output.parent.mkdir(parents=True, exist_ok=True)
    started_at = time.time()
    # ManimGL's CLI resolution option takes precedence over scene-level config.
    # Force a vertical 9:16 frame so the MP4 is suitable for YouTube Shorts.
    command = [executable, str(scene_file), args.class_name, "-w", "-r", "1080x1920"]
    print("Running ManimGL:", " ".join(command), flush=True)
    subprocess.run(command, check=True, cwd=output.parent)

    # ManimGL 1.7.2 writes videos under its configured media directory
    # (the default is often build/manim/videos), not necessarily output.parent/media.
    # Search the complete isolated output workspace for a newly created MP4.
    candidates = [
        path for path in output.parent.rglob("*.mp4")
        if path.is_file()
        and path.resolve() != output
        and path.stat().st_mtime >= started_at - 2
    ]
    if not candidates:
        raise RuntimeError(
            f"ManimGL completed but no newly rendered MP4 was found under {output.parent}"
        )

    candidates.sort(key=lambda path: path.stat().st_mtime, reverse=True)
    shutil.copy2(candidates[0], output)
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError(f"ManimGL output is missing or empty: {output}")
    print(f"ManimGL asset ready: {output} ({output.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
