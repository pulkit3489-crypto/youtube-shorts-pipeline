#!/usr/bin/env python3
"""Fail-closed visual release audit for a rendered Short."""
from __future__ import annotations
import argparse, base64, json, os, re, subprocess, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path

MIN_SCORE = 8.0  # minimum release threshold
TARGET_SCORE = 8.5  # preferred quality target; reported separately, never faked as a pass
GEMINI_TIMEOUT_SECONDS = max(30, int(os.environ.get("GEMINI_TIMEOUT_SECONDS", "180")))
MODEL = os.environ.get("GEMINI_VISION_MODEL", "gemini-flash-latest").strip() or "gemini-flash-latest"
FALLBACK_MODELS = (
    "gemini-3.5-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-3.1-flash-lite",
    "gemini-3.1-flash-lite-preview",
    "gemini-3-flash-preview",
    "gemini-2.5-flash",
    "gemini-2.0-flash",
)
RETRYABLE_STATUSES = {429, 500, 502, 503, 504}

def command(args: list[str]) -> str:
    result = subprocess.run(args, check=True, capture_output=True, text=True)
    return result.stdout.strip()

def make_contact_sheet(video: Path, duration: float, target: Path) -> None:
    from PIL import Image, ImageDraw
    stamps = sorted(set(max(0.1, min(duration - 0.1, duration * p)) for p in
                        (0.01, 0.12, 0.25, 0.38, 0.50, 0.62, 0.75, 0.88, 0.97)))
    tw, th, lh = 256, 456, 26
    sheet = Image.new("RGB", (tw * 3, (th + lh) * 3), (18, 22, 30))
    draw = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory(prefix="short-visual-qa-") as tmp:
        for i, seconds in enumerate(stamps):
            frame = Path(tmp) / f"frame-{i:02d}.jpg"
            base = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
            seek = f"{seconds:.3f}"
            vf = "scale=256:455:force_original_aspect_ratio=decrease,pad=256:456:(ow-iw)/2:(oh-ih)/2,crop=256:455:0:0"
            attempts = (
                [*base, "-ss", seek, "-i", str(video), "-map", "0:v:0", "-an", "-sn", "-dn",
                 "-frames:v", "1", "-vf", vf, "-q:v", "3", str(frame)],
                [*base, "-i", str(video), "-ss", seek, "-map", "0:v:0", "-an", "-sn", "-dn",
                 "-frames:v", "1", "-vf", vf, "-q:v", "3", str(frame)],
            )
            errors = []
            for extract_args in attempts:
                try:
                    frame.unlink(missing_ok=True)
                    subprocess.run(extract_args, check=True, capture_output=True, text=True)
                    if frame.is_file() and frame.stat().st_size > 0:
                        break
                except (subprocess.CalledProcessError, OSError) as exc:
                    detail = (exc.stderr or str(exc)).strip()[-1200:]
                    errors.append(detail)
            else:
                raise RuntimeError(
                    f"Could not extract QA frame at {seconds:.2f}s after fast and accurate seek: "
                    + " | ".join(errors)
                )
            with Image.open(frame) as im:
                x, y = (i % 3) * tw, (i // 3) * (th + lh)
                sheet.paste(im.convert("RGB"), (x, y))
                draw.text((x + 8, y + th + 7), f"Frame {i + 1} | {seconds:.1f}s", fill=(245, 245, 245))
    sheet.save(target, format="JPEG", quality=80, optimize=True, progressive=True)

def _gemini_audit_once(api_key: str, model: str, prompt: str, image_b64: str) -> dict:
    payload = {"contents": [{"parts": [
        {"text": prompt},
        {"inline_data": {"mime_type": "image/jpeg", "data": image_b64}}
    ]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1, "maxOutputTokens": 1800}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=GEMINI_TIMEOUT_SECONDS) as response:
        data = json.loads(response.read().decode("utf-8"))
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

def gemini_audit(api_key: str, model: str, prompt: str, image_path: Path, single_attempt: bool = False, fallback_once: bool = False) -> tuple[dict, str]:
    image_b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
    candidates: list[str] = []
    for candidate in ((model,) if single_attempt else (model, *FALLBACK_MODELS)):
        if candidate and candidate not in candidates:
            candidates.append(candidate)
    last_error: Exception | None = None
    for candidate in candidates:
        for attempt in range(1 if (single_attempt or fallback_once) else 2):
            try:
                return _gemini_audit_once(api_key, candidate, prompt, image_b64), candidate
            except urllib.error.HTTPError as exc:
                body = exc.read().decode("utf-8", errors="replace")[:800]
                last_error = RuntimeError(f"Gemini visual audit HTTP {exc.code} ({candidate}): {body}")
                if exc.code == 429 or exc.code == 404:
                    print(f"WARN: Visual QA model '{candidate}' returned HTTP {exc.code}; switching model.", file=sys.stderr)
                    break
                if exc.code in RETRYABLE_STATUSES and attempt == 0 and not (single_attempt or fallback_once):
                    print(f"WARN: Visual QA model '{candidate}' returned HTTP {exc.code}; retrying in 4s.", file=sys.stderr)
                    time.sleep(4)
                    continue
                if exc.code in RETRYABLE_STATUSES:
                    print(f"WARN: Visual QA model '{candidate}' still failing (HTTP {exc.code}); switching model.", file=sys.stderr)
                    break
                raise last_error from exc
            except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, RuntimeError) as exc:
                last_error = exc
                if attempt == 0 and not single_attempt:
                    print(f"WARN: Visual QA model '{candidate}' failed ({type(exc).__name__}); retrying in 2s.", file=sys.stderr)
                    time.sleep(2)
                    continue
                print(f"WARN: Visual QA model '{candidate}' failed ({type(exc).__name__}); switching model.", file=sys.stderr)
    raise RuntimeError(f"Gemini visual audit unavailable across models {candidates} (timeout={GEMINI_TIMEOUT_SECONDS}s): {last_error}")

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--episode-json")
    ap.add_argument("--report", required=True)
    ap.add_argument("--reference-calibration", action="store_true",
                    help="Score an owner-supplied reference clip against the generic quality rubric, not an episode brief.")
    ap.add_argument("--single-attempt", action="store_true",
                    help="Use only the configured vision model once; no fallback-model retries.")
    ap.add_argument("--fallback-once", action="store_true",
                    help="Try the configured model and fallback models once each, without retrying a model.")
    args = ap.parse_args()
    video = Path(args.video)
    episode_path = Path(args.episode_json) if args.episode_json else None
    report_path = Path(args.report)
    if not args.reference_calibration and episode_path is None:
        raise RuntimeError("--episode-json is required unless --reference-calibration is enabled")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY is required; visual release audit fails closed without it")
    if not video.is_file() or (not args.reference_calibration and (episode_path is None or not episode_path.is_file())):
        raise RuntimeError("Rendered video or required episode brief is missing")
    probe = json.loads(command(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "json", str(video)]))
    duration = float(probe.get("format", {}).get("duration", 0))
    if duration < 8:
        raise RuntimeError(f"Video duration too short for visual QA: {duration:.2f}s")
    ep = json.loads(episode_path.read_text(encoding="utf-8")) if episode_path else {}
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
                   "animation": (sh.get("animation") or {}).get("beats", []),
                   "characters": (sh.get("asset_specifications") or {}).get("characters", []),
                   "objects": (sh.get("asset_specifications") or {}).get("objects", []),
                   "background": (sh.get("asset_specifications") or {}).get("background", {})}
                  for sh in (ep.get("shots") or []) if isinstance(sh, dict)]
    }
    if args.reference_calibration:
        prompt = (
            "Strictly review this 3x3 contact sheet from an owner-supplied reference Short. "
            "This is a QA calibration test, not an episode production review. Judge only transferable "
            "craft quality visible in the clip: coherent and consistent subjects/characters, story-relevant "
            "environment, composition and subject readability, visual continuity between shots, caption "
            "readability/safe placement, lighting/material/depth polish. Do not require the owner's Kiggy "
            "character, the pipeline's exact art style, or any particular story/setting. Do not reward the "
            "clip merely because it is a reference. Score conservatively from 0-10. Set hard_fail=true for "
            "severe cropping, unreadable action, broken/blank scenes, major visual inconsistency, or "
            "unusable captions. Do NOT infer motion smoothness from stills; set motion_review_required=true. "
            "Return ONLY JSON with keys overall_score (number), category_scores (object with the six category "
            "names: character_consistency, background_quality, composition, scene_story_match, caption_quality, "
            "visual_polish), hard_fail (boolean), motion_review_required (boolean), defects (array of short "
            "strings), decision (PASS or REJECT). PASS only if overall_score >= 8, every category >= 7, "
            "and hard_fail is false. This calibration pass checks whether the QA rubric can recognize a "
            "strong reference; it does not certify generated videos or replace human review."
        )
    else:
        prompt = (
            "Strictly review this 3x3 contact sheet sampled across a finished vertical animated Short. "
            "The channel uses an approved 2.5D Hybrid style: thick ink-outlined illustrated LitCard characters "
            "(with smooth wrap lighting, rim highlights, and grounded contact shadows) inside richly textured, "
            "layered 3D diorama worlds. Do NOT penalize characters simply for being stylized 2.5D illustrated cards. "
            "Compare frames with the episode brief. Score 0-10: character_consistency (same hero identity, "
            "outfit, hair, no leaf on head, and proportions matching the brief; clean ink-outlined 2.5D art); "
            "background_quality (rich layered story-relevant 3D setting with grounded floor and real materials, "
            "not blank/flat/untextured slabs or random text boards); composition (hero/action readable, not "
            "unintentionally cropped, buried, or tiny); scene_story_match; caption_quality (readable phrase groups "
            "and safe placement, no awkward flicker); visual_polish (lighting, rim contrast, contact shadows, "
            "depth, coherent palette). Inspect the 3x3 sheet for shot-to-shot variety: camera framing and angle "
            "should change when the action changes, while the same physical location keeps coherent geography. "
            "Backgrounds must show layered foreground, midground, and far-ground depth with grounded, story-specific "
            "materials; reject flat colour slabs, empty repeated backdrops, random decorative geometry, or props "
            "that do not belong in the scene. Captions should be short (about 1-3 words per phrase), high contrast, "
            "well timed, and clear of faces and key action. Set hard_fail=true for blank/placeholder background, unrelated random "
            "text/sign board, severely cropped or missing hero, unlit floating sticker with no contact shadow, "
            "inconsistent main character (wrong hair/jacket or leaf on head), or major mismatch to brief. "
            "Inspect every sampled frame against the shot choreography and physical state declarations. Verify collisional bounding (visible contact, grounding, no gaps or penetration), raycast occlusion (required subjects and contact points remain visible unless intentional occlusion is declared), and material state transitions (initial/intermediate/final states appear in declared order and persist across cuts). Treat any visible mismatch as hard_fail=true and REJECT regardless of average score. Check retained asset identity and continuity across cuts. Do NOT infer continuous motion smoothness or mathematically correct collision solving from stills; set motion_review_required=true and preserve this limitation in the report. Be conservative; if unsure REJECT. "
            "Return ONLY JSON with keys overall_score (number), category_scores (object with the six category names), "
            "hard_fail (boolean), motion_review_required (boolean), defects (array of short strings), decision (PASS or REJECT). "
            "PASS only if overall_score >= 8, every category >= 7, and hard_fail is false. "
            "Treat 8.5 or higher as the preferred target, but never lower the minimum pass threshold of 8.0.\\n\\nEPISODE BRIEF:\\n"
            + json.dumps(brief, ensure_ascii=False)[:14000]
        )
    with tempfile.TemporaryDirectory(prefix="short-visual-qa-") as tmp:
        contact = Path(tmp) / "contact-sheet.jpg"
        make_contact_sheet(video, duration, contact)
        result, used_model = gemini_audit(key, MODEL, prompt, contact, single_attempt=args.single_attempt, fallback_once=args.fallback_once)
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
    report = {"video": str(video), "duration_seconds": round(duration, 2), "model": used_model,
              "threshold": {"overall_minimum": MIN_SCORE, "overall_target": TARGET_SCORE, "each_category": 7.0}, "passed": passed, "reference_calibration_only": args.reference_calibration,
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
