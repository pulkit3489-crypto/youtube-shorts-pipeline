#!/usr/bin/env python3
"""Fail-closed visual release audit for a rendered Short."""
from __future__ import annotations
import argparse, base64, json, os, re, subprocess, sys, tempfile, urllib.error, urllib.request
from pathlib import Path

MIN_SCORE = 8.0
MODEL = os.environ.get("GEMINI_VISION_MODEL", "gemini-flash-latest")

def command(args: list[str]) -> str:
    result = subprocess.run(args, check=True, capture_output=True, text=True)
    return result.stdout.strip()

def make_contact_sheet(video: Path, duration: float, target: Path) -> None:
    from PIL import Image, ImageDraw
    stamps = sorted(set(max(0.1, min(duration - 0.1, duration * p)) for p in
                        (0.01, 0.12, 0.25, 0.38, 0.50, 0.62, 0.75, 0.88, 0.97)))
    tw, th, lh = 360, 640, 34
    sheet = Image.new("RGB", (tw * 3, (th + lh) * 3), (18, 22, 30))
    draw = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory(prefix="short-visual-qa-") as tmp:
        for i, seconds in enumerate(stamps):
            frame = Path(tmp) / f"frame-{i:02d}.jpg"
            command(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss",
                     f"{seconds:.3f}", "-i", str(video), "-frames:v", "1",
                     "-vf", "scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2",
                     "-q:v", "3", str(frame)])
            if not frame.exists():
                raise RuntimeError(f"Could not extract QA frame at {seconds:.2f}s")
            with Image.open(frame) as im:
                x, y = (i % 3) * tw, (i // 3) * (th + lh)
                sheet.paste(im.convert("RGB"), (x, y))
                draw.text((x + 8, y + th + 7), f"Frame {i + 1} | {seconds:.1f}s", fill=(245, 245, 245))
    sheet.save(target, format="JPEG", quality=88, optimize=True)

def gemini_audit(api_key: str, model: str, prompt: str, image_path: Path) -> dict:
    payload = {"contents": [{"parts": [
        {"text": prompt},
        {"inline_data": {"mime_type": "image/jpeg",
                         "data": base64.b64encode(image_path.read_bytes()).decode("ascii")}}
    ]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1, "maxOutputTokens": 1800}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:800]
        raise RuntimeError(f"Gemini visual audit HTTP {exc.code}: {body}") from exc
    try:
        answer = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("Gemini visual audit returned no usable answer") from exc
    tick = chr(96)
    if answer.startswith(tick * 3):
        answer = answer.strip(tick).strip()
        if answer.lower().startswith("json"):
            answer = answer[4:].strip()
    result = json.loads(answer)
    if not isinstance(result, dict):
        raise RuntimeError("Visual audit response was not a JSON object")
    return result

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--episode-json", required=True)
    ap.add_argument("--report", required=True)
    args = ap.parse_args()
    video, episode_path, report_path = Path(args.video), Path(args.episode_json), Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY is required; visual release audit fails closed without it")
    if not video.is_file() or not episode_path.is_file():
        raise RuntimeError("Rendered video or episode brief is missing")
    probe = json.loads(command(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "json", str(video)]))
    duration = float(probe.get("format", {}).get("duration", 0))
    if duration < 8:
        raise RuntimeError(f"Video duration too short for visual QA: {duration:.2f}s")
    ep = json.loads(episode_path.read_text(encoding="utf-8"))
    brand_path = Path(__file__).resolve().parent.parent / "brand.json"
    brand = json.loads(brand_path.read_text(encoding="utf-8")) if brand_path.is_file() else {}
    host = brand.get("host") or {}
    brief = {
        "channel_character_lock": {
            "name": host.get("name"),
            "hero_marker": host.get("hero_marker"),
            "costume": host.get("costume"),
            "head_shape": host.get("head_shape"),
            "hair_rule": "Match the latest master character reference; never add a leaf to the head or cap.",
        },
        "title": ep.get("title"), "narration": ep.get("narration_plain") or ep.get("narration"),
        "track": ep.get("track"),
        "shots": [{"visual": sh.get("visual"), "camera": sh.get("camera"),
                   "characters": (sh.get("asset_specifications") or {}).get("characters", []),
                   "background": (sh.get("asset_specifications") or {}).get("background", {})}
                  for sh in (ep.get("shots") or []) if isinstance(sh, dict)]
    }
    prompt = (
        "Strictly review this 3x3 contact sheet sampled across a finished vertical animated Short. "
        "Compare frames with the episode brief. Score 0-10: character_consistency (same hero identity, "
        "outfit and proportions; dimensional stylized 3D, not flat cut-outs); background_quality "
        "(rich layered story-relevant setting, not blank/flat/random text boards); composition "
        "(hero/action readable, not unintentionally cropped or tiny); scene_story_match; caption_quality "
        "(readable phrase groups and safe placement, no awkward single-word flicker); visual_polish "
        "(lighting, depth, materials, coherent style). Set hard_fail=true for blank/placeholder background, "
        "unrelated random text/sign board, severely cropped hero, obvious cardboard cut-out look, "
        "inconsistent main character, or major mismatch to brief. Do NOT infer motion smoothness from stills; "
        "set motion_review_required=true. Be conservative; if unsure REJECT. Return ONLY JSON with keys "
        "overall_score (number), category_scores (object with the six category names), hard_fail (boolean), "
        "motion_review_required (boolean), defects (array of short strings), decision (PASS or REJECT). "
        "PASS only if overall_score >= 8, every category >= 7, and hard_fail is false.\n\nEPISODE BRIEF:\n"
        + json.dumps(brief, ensure_ascii=False)[:14000]
    )
    with tempfile.TemporaryDirectory(prefix="short-visual-qa-") as tmp:
        contact = Path(tmp) / "contact-sheet.jpg"
        make_contact_sheet(video, duration, contact)
        result = gemini_audit(key, MODEL, prompt, contact)
    scores = result.get("category_scores") or {}
    names = ("character_consistency", "background_quality", "composition",
             "scene_story_match", "caption_quality", "visual_polish")
    try:
        overall = float(result.get("overall_score", 0))
        vals = [float(scores[n]) for n in names]
    except (TypeError, ValueError, KeyError) as exc:
        raise RuntimeError("Visual audit omitted required numeric scores") from exc
    passed = (str(result.get("decision", "")).upper() == "PASS"
              and result.get("hard_fail") is False and overall >= MIN_SCORE and min(vals) >= 7)
    report = {"video": str(video), "duration_seconds": round(duration, 2), "model": MODEL,
              "threshold": {"overall": MIN_SCORE, "each_category": 7.0}, "passed": passed,
              "audit": result, "limitations": [
                  "Contact-sheet review cannot verify smooth motion, flicker, audio sync, or every frame.",
                  "Automated model judgment is a screening layer, not a guarantee.",
                  "Human review is still required before changing a private/unlisted upload to public."
              ]}
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"passed": passed, "overall_score": overall, "category_scores": scores,
                      "defects": result.get("defects", [])}, ensure_ascii=False))
    if not passed:
        raise RuntimeError("Visual QA rejected this render. Upload/publishing is blocked.")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"VISUAL QA FAIL-CLOSED: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1)
