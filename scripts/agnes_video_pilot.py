#!/usr/bin/env python3
"""Generate ONE Agnes image-reference scene clip for a safe Wiki Kiwi pilot.

This is deliberately not wired into the scheduled publishing workflow. It lets us
visually validate character identity, motion, scene fit and portrait orientation
before Agnes is allowed to replace any part of the production renderer.
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API_ROOT = os.environ.get("AGNES_API_ROOT", "https://apihub.agnes-ai.com/v1").rstrip("/")
VIDEO_MODEL = os.environ.get("AGNES_VIDEO_MODEL", "agnes-video-2.5-flash")
IMAGE_MODEL = os.environ.get("AGNES_IMAGE_MODEL", "agnes-image-2.5-flash")


def request_json(url: str, key: str, payload: dict | None = None, timeout: int = 120) -> dict:
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="GET" if payload is None else "POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            body = response.read().decode("utf-8")
            parsed = json.loads(body) if body else {}
            if not isinstance(parsed, dict):
                raise RuntimeError("Agnes API returned a non-object JSON response")
            return parsed
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1200]
        raise RuntimeError(f"Agnes API HTTP {exc.code}: {detail}") from exc


def image_as_data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def host_reference_image(path: Path, key: str) -> str:
    """Use Agnes image-to-image 'keep unchanged' upload convention to obtain URL."""
    payload = {
        "model": IMAGE_MODEL,
        "prompt": "Keep the supplied reference image exactly unchanged. Do not redraw, crop, restyle, or alter the character.",
        "size": "768x1360",
        "n": 1,
        "extra_body": {
            "response_format": "url",
            "image": image_as_data_uri(path),
        },
    }
    result = request_json(f"{API_ROOT}/images/generations", key, payload, timeout=180)
    items = result.get("data") or []
    url = items[0].get("url") if items and isinstance(items[0], dict) else None
    if not url:
        raise RuntimeError(f"Agnes did not return a hosted reference-image URL: {result}")
    return str(url)


def shot_prompt(shot: dict, episode: dict) -> str:
    spec = shot.get("asset_specifications") or {}
    characters = spec.get("characters") or []
    background = spec.get("background") or {}
    objects = spec.get("objects") or []
    beats = ((shot.get("animation") or {}).get("beats") or [])
    beat_text = []
    for beat in beats:
        if isinstance(beat, dict):
            parts = [beat.get(k) for k in (
                "subject_asset_id", "movement", "duration_and_easing",
                "secondary_motion", "physics_and_contact",
            )]
            beat_text.append("; ".join(str(x).strip() for x in parts if x))
    details = [
        f"Episode: {episode.get('title', 'Wiki Kiwi episode')}.",
        f"Action and visual: {shot.get('visual', '')}.",
        f"Camera: {shot.get('camera', 'medium cinematic shot, character clearly visible')}.",
        f"Environment: {json.dumps(background, ensure_ascii=False)}",
        f"Other characters: {json.dumps(characters, ensure_ascii=False)}",
        f"Props: {json.dumps(objects, ensure_ascii=False)}",
        f"Timed action beats: {' | '.join(beat_text)}",
        "Use the supplied reference image as the identity and design anchor for Kiggy. "
        "Preserve the exact face, hair silhouette, green varsity jacket with cream sleeves, "
        "white kiwi-logo shirt, dark trousers and green/white shoes. No leaf, no hat. "
        "Kiggy must visibly perform the described action with full-body movement and "
        "natural secondary motion; do not leave the character standing still.",
        "Polished stylized Roblox-like 3D toy animation, dimensional geometry, "
        "soft contact shadows, rich layered story-specific environment, foreground/midground/background, "
        "motivated environmental movement, cinematic depth. Not flat 2D cut-outs, not a static poster.",
        "Vertical 9:16 composition. Keep the main character fully inside frame with head and feet visible. "
        "No title cards, random text, subtitles, logos, watermarks, or unrelated boards.",
    ]
    return "\n".join(str(x) for x in details if x)


def probe_dimensions(path: Path) -> tuple[int, int]:
    import subprocess
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "json", str(path)],
        check=True, capture_output=True, text=True, timeout=30,
    )
    streams = json.loads(result.stdout).get("streams") or []
    if not streams:
        raise RuntimeError("ffprobe found no video stream in Agnes output")
    return int(streams[0]["width"]), int(streams[0]["height"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episode-json", required=True, type=Path)
    parser.add_argument("--reference-image", required=True, type=Path,
                        help="Kiggy front-view master reference image.")
    parser.add_argument("--back-reference-image", type=Path,
                        help="Optional back-view reference image for outfit/silhouette continuity.")
    parser.add_argument("--shot", type=int, default=1, help="1-based shot number (default: 1)")
    parser.add_argument("--seconds", type=int, default=5, choices=range(4, 13))
    parser.add_argument("--out-dir", type=Path, default=Path("build/agnes-pilot"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not args.episode_json.is_file() or not args.reference_image.is_file():
        parser.error("episode JSON and front-view reference image must both exist")
    if args.back_reference_image and not args.back_reference_image.is_file():
        parser.error("back-view reference image does not exist")
    episode = json.loads(args.episode_json.read_text(encoding="utf-8"))
    shots = episode.get("shots") or []
    if args.shot < 1 or args.shot > len(shots):
        parser.error(f"--shot must be between 1 and {len(shots)}")
    prompt = shot_prompt(shots[args.shot - 1], episode)
    payload = {
        "model": VIDEO_MODEL,
        "prompt": prompt,
        "mode": "reference",
        "seconds": str(args.seconds),
        "size": "720P",
        "aspect_ratio": "9:16",
        "images": ["<hosted-front-reference-url>"] + (["<hosted-back-reference-url>"] if args.back_reference_image else []),
    }
    if args.dry_run:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        print("DRY RUN: no API calls made.")
        return 0

    key = os.environ.get("AGNES_API_KEY", "").strip()
    if not key:
        raise SystemExit("AGNES_API_KEY is missing. Add it as a GitHub Actions secret or local environment variable; never commit it.")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    print("Uploading the master reference image to Agnes...")
    image_urls = [host_reference_image(args.reference_image, key)]
    if args.back_reference_image:
        print("Uploading the back-view reference image to Agnes...")
        image_urls.append(host_reference_image(args.back_reference_image, key))
    payload["images"] = image_urls
    print(f"Submitting one {args.seconds}s portrait reference-video task using {VIDEO_MODEL}...")
    submitted = request_json(f"{API_ROOT}/videos", key, payload, timeout=180)
    task_id = submitted.get("video_id") or submitted.get("task_id") or submitted.get("id")
    if not task_id:
        raise RuntimeError(f"Agnes submit response did not contain a task identifier: {submitted}")
    print(f"Task accepted: {task_id}")

    deadline = time.monotonic() + 30 * 60
    while time.monotonic() < deadline:
        time.sleep(15)
        status = request_json(f"{API_ROOT}/videos/{task_id}", key, timeout=60)
        state = str(status.get("status") or "").lower()
        print(f"Agnes status: {state or 'unknown'} ({status.get('progress', '?')}%)")
        if state == "failed":
            raise RuntimeError(f"Agnes generation failed: {status.get('error')}")
        if state == "completed":
            video_url = status.get("url")
            if not video_url and isinstance(status.get("metadata"), dict):
                video_url = status["metadata"].get("url")
            if not video_url:
                raise RuntimeError(f"Agnes completed without a downloadable URL: {status}")
            target = args.out_dir / f"agnes-shot-{args.shot:02d}.mp4"
            req = urllib.request.Request(str(video_url), headers={"User-Agent": "WikiKiwi-AgnesPilot/1.0"})
            with urllib.request.urlopen(req, timeout=180) as response:
                target.write_bytes(response.read())
            width, height = probe_dimensions(target)
            print(f"Saved {target} ({width}x{height})")
            if width >= height:
                raise RuntimeError(
                    f"Agnes output is not portrait ({width}x{height}); keep this pilot out of production."
                )
            print("Portrait container check passed. Visually inspect character identity and motion before integration.")
            return 0
    raise TimeoutError("Agnes task did not finish within 30 minutes; task was not resubmitted.")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit("Interrupted. Existing Agnes task may still be running; do not resubmit blindly.")
