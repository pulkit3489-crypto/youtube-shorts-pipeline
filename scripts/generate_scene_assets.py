#!/usr/bin/env python3
"""
Generate episode-specific illustrated visual assets using Gemini Imagen API.
Reuses the existing GEMINI_API_KEY secret (no new credentials required).

Outputs (when GEMINI_API_KEY is available and generation succeeds):
  - <out-dir>/assets/backdrop_hook.png    (9:16 stylized cartoon background for opening hook)
  - <out-dir>/assets/backdrop_reveal.png  (9:16 stylized cartoon background for reveal)
  - <out-dir>/assets/hero_prop.png        (1:1 hero object illustration)
  - <out-dir>/generated_assets.json       (manifest of generated assets & prompts)

Always exits 0 on missing key or transient API errors so the daily pipeline never breaks.
"""
import argparse
import base64
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

STYLE_LOCK = (
    "2.5D hybrid thick-outlined cartoon illustration, warm ink outlines (#160C0E), "
    "rich cel shading, vibrant cinematic lighting, violet shadows, no text, no watermarks, "
    "clean composition leaving open space in the center for foreground character and captions"
)

IMAGEN_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "imagen-3.0-generate-002:predict"
)


def call_imagen(api_key: str, prompt: str, aspect_ratio: str = "9:16", timeout: int = 60) -> bytes | None:
    payload = json.dumps({
        "instances": [{"prompt": prompt}],
        "parameters": {"sampleCount": 1, "aspectRatio": aspect_ratio},
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{IMAGEN_ENDPOINT}?key={api_key}",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        preds = data.get("predictions") or []
        if not preds:
            return None
        b64 = preds[0].get("bytesBase64Encoded")
        return base64.b64decode(b64) if b64 else None
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")[:240]
        print(f"WARN: Imagen HTTP {exc.code}: {body}", flush=True)
        return None
    except Exception as exc:
        print(f"WARN: Imagen request failed ({type(exc).__name__}: {exc})", flush=True)
        return None


def build_prompts(ep: dict) -> list[tuple[str, str, str]]:
    title = str(ep.get("title") or "Surprising physics experiment").strip()
    shots = ep.get("shots") or []
    hook_visual = ""
    reveal_visual = ""
    if shots and isinstance(shots[0], dict):
        hook_visual = str(shots[0].get("visual") or shots[0].get("action") or "").strip()
    if len(shots) >= 3:
        mid = shots[len(shots) // 2]
        if isinstance(mid, dict):
            reveal_visual = str(mid.get("visual") or mid.get("action") or "").strip()
    hero = str((ep.get("scene_assets") or {}).get("heroProp") or ep.get("hero_prop") or title).strip()

    hook_desc = hook_visual or f"Dramatic opening scene illustrating: {title}"
    reveal_desc = reveal_visual or f"Cross-section x-ray mechanism reveal showing how it works: {title}"
    return [
        ("backdrop_hook.png", "9:16", f"{hook_desc}. {STYLE_LOCK}."),
        ("backdrop_reveal.png", "9:16", f"{reveal_desc}. Cool indigo workshop lighting with glowing cyan and gold accents. {STYLE_LOCK}."),
        ("hero_prop.png", "1:1", f"Clean centered illustration of {hero}, bold ink outline, dramatic rim light, solid dark indigo studio backdrop. {STYLE_LOCK}."),
    ]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-json", required=True, help="Path to episode.json")
    ap.add_argument("--out-dir", required=True, help="Output directory for generated assets")
    ap.add_argument("--dry-run", action="store_true", help="Write prompt manifest without calling API")
    args = ap.parse_args()

    ep_path = Path(args.episode_json)
    out_dir = Path(args.out_dir)
    assets_dir = out_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    ep = json.loads(ep_path.read_text(encoding="utf-8")) if ep_path.exists() else {}
    prompts = build_prompts(ep)
    manifest: dict = {"generated": [], "prompts": [], "status": "skipped"}

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if args.dry_run or not api_key:
        reason = "dry-run" if args.dry_run else "GEMINI_API_KEY not set"
        manifest["status"] = f"skipped ({reason})"
        manifest["prompts"] = [{"file": f, "aspect": ar, "prompt": p} for f, ar, p in prompts]
        (out_dir / "generated_assets.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"INFO: Skipping Imagen asset generation ({reason}); wrote prompt manifest.", flush=True)
        return 0

    for filename, aspect, prompt in prompts:
        manifest["prompts"].append({"file": filename, "aspect": aspect, "prompt": prompt})
        img_bytes = call_imagen(api_key, prompt, aspect_ratio=aspect)
        if img_bytes:
            target = assets_dir / filename
            target.write_bytes(img_bytes)
            manifest["generated"].append(str(target))
            print(f"    Generated {target} ({len(img_bytes)} bytes, {aspect})", flush=True)
        else:
            print(f"    Skipped {filename} (API returned no image).", flush=True)

    manifest["status"] = "ok" if manifest["generated"] else "fallback"
    (out_dir / "generated_assets.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"AI asset generation finished: {len(manifest['generated'])}/{len(prompts)} assets generated.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
