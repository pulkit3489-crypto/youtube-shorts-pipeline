#!/usr/bin/env python3
"""Render an optional ManimGL (3b1b) insert for later use by Remotion.

This intentionally uses the ManimGL CLI, not the incompatible Manim Community
CLI. Install the optional requirements-manim.txt before invoking it.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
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
    command = (
        [executable, str(scene_file), args.class_name, "-w"]
        if executable
        else [sys.executable, "-m", "manimlib", str(scene_file), args.class_name, "-w"]
    )

    # Run from the destination folder so ManimGL's default media/ output is
    # isolated from the main Remotion project and easy to locate.
    output.parent.mkdir(parents=True, exist_ok=True)
    media_root = output.parent / "media" / "videos"
    started_at = time.time()
    print("Running ManimGL:", " ".join(command), flush=True)
    subprocess.run(command, check=True, cwd=output.parent)

    candidates = []
    if media_root.exists():
        candidates = [
            path for path in media_root.rglob("*.mp4")
            if path.is_file() and path.stat().st_mtime >= started_at - 2
        ]
    if not candidates:
        raise RuntimeError(
            f"ManimGL completed but no newly rendered MP4 was found under {media_root}. "
            "Check the ManimGL CLI output and custom_config.yml video_dir settings."
        )

    candidates.sort(key=lambda path: path.stat().st_mtime, reverse=True)
    shutil.copy2(candidates[0], output)
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError(f"ManimGL output copy is missing or empty: {output}")
    print(f"ManimGL asset ready: {output} ({output.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
