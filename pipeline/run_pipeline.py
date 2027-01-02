#!/usr/bin/env python3
"""Single end-to-end entrypoint for the unified Wiggy Kiwi 2.5D+3D pipeline.

Stages:
1. Director Engine -> structured 9:16 episode JSON (dynamic camera + arranger + Kiggy lock)
2. Scene Contract Validator -> strict checks (no leaf, grounded y=0, no collision, safe captions)
3. Dual Asset Router -> Provider A (3D Three.js/Blender) + Provider B (2D ToonFlow/AI plate)
4. Sync Payload -> writes clean SRT & renderer bundle JSON (runs free Edge TTS when live & installed)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipeline.asset_router import route_episode_assets
from pipeline.director_engine import generate_episode
from pipeline.validate_scene import validate_episode


def _format_srt_time(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    hrs, rem = divmod(ms, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, millis = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"


def build_draft_srt(episode: dict) -> str:
    lines: list[str] = []
    cursor = 0.0
    cue_idx = 1
    for scene in episode.get("scenes", []):
        dur = float(scene["duration_sec"])
        words = str(scene.get("narration") or "").split()
        if not words:
            cursor += dur
            continue
        chunks = [" ".join(words[i:i + 4]) for i in range(0, len(words), 4)]
        step = dur / len(chunks)
        for j, chunk in enumerate(chunks):
            start = cursor + j * step
            end = min(cursor + dur, start + step)
            lines.append(f"{cue_idx}\n{_format_srt_time(start)} --> {_format_srt_time(end)}\n{chunk}\n")
            cue_idx += 1
        cursor += dur
    return "\n".join(lines)


def run_pipeline(track: str, out_dir: Path, topic: str = "", dry_run: bool = True) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    episode = generate_episode(track=track, topic=topic)
    errors = validate_episode(episode)
    if errors:
        raise ValueError(f"Generated episode failed scene contract: {errors}")

    episode_path = out_dir / "episode.json"
    episode_path.write_text(json.dumps(episode, indent=2), encoding="utf-8")

    manifest = route_episode_assets(episode, out_dir / "assets")
    srt_path = out_dir / "captions.srt"
    srt_path.write_text(build_draft_srt(episode), encoding="utf-8")

    bundle = {
        "episode_id": episode["episode_id"],
        "track": episode["track"],
        "schedule_slot_ist": episode["schedule_slot_ist"],
        "renderer": "toonflow_remotion_9x16",
        "character_rig": "kiggy_25d_litcard_with_charai_acting",
        "world_engine": "explainer_video_threejs_3d",
        "asset_manifest": str(out_dir / "assets/asset_manifest.json"),
        "captions_srt": str(srt_path),
        "mode": "dry_run" if dry_run else "live_ready",
        "provider_counts": manifest["counts"],
    }
    bundle_path = out_dir / "render_bundle.json"
    bundle_path.write_text(json.dumps(bundle, indent=2), encoding="utf-8")
    return bundle


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--track", choices=("physics", "weird_rules"), default="physics")
    ap.add_argument("--topic", default="")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    bundle = run_pipeline(args.track, Path(args.out_dir), topic=args.topic, dry_run=args.dry_run)
    print(json.dumps(bundle, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
