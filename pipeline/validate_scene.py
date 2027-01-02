#!/usr/bin/env python3
"""Strict validator for the unified 9:16 2.5D LitCard + 3D scene contract."""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

ALLOWED_PROVIDERS = {"provider_a_3d", "provider_b_2d"}
ALLOWED_MOODS = {"curious", "comedy", "emotional", "horror", "thriller", "bittersweet"}
ALLOWED_SLOTS = {"09:30", "19:30"}
FORBIDDEN_HEAD_WORDS = re.compile(r"\b(head\s*leaf|leaf\s*on\s*(head|cap)|sprout\s*on\s*head)\b", re.IGNORECASE)
HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")


def validate_episode(data: dict) -> list[str]:
    """Return a list of validation errors (empty list means valid)."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Episode payload must be a JSON object."]

    for key in (
        "episode_id", "track", "title", "aspect_ratio", "fps", "resolution",
        "schedule_slot_ist", "character_lock", "opening_hook", "narration_plain",
        "narration_directed", "music_mood", "scenes",
    ):
        if key not in data:
            errors.append(f"Missing required top-level key: {key}")

    if data.get("aspect_ratio") != "9:16":
        errors.append("aspect_ratio must be '9:16'.")
    if data.get("fps") != 30:
        errors.append("fps must be 30.")
    res = data.get("resolution") or {}
    if res.get("width") != 1080 or res.get("height") != 1920:
        errors.append("resolution must be 1080x1920.")
    if data.get("track") not in {"physics", "weird_rules"}:
        errors.append("track must be 'physics' or 'weird_rules'.")
    if data.get("schedule_slot_ist") not in ALLOWED_SLOTS:
        errors.append("schedule_slot_ist must be '09:30' or '19:30'.")
    if data.get("music_mood") not in ALLOWED_MOODS:
        errors.append(f"music_mood must be one of {sorted(ALLOWED_MOODS)}.")

    # Lock Kiggy 2.5D LitCard identity & forbid head leaf
    lock = data.get("character_lock") or {}
    if lock.get("name") != "Kiggy":
        errors.append("character_lock.name must be 'Kiggy'.")
    if lock.get("render_mode") != "2.5d_litcard":
        errors.append("character_lock.render_mode must be '2.5d_litcard'.")
    if lock.get("head_leaf_allowed") is not False:
        errors.append("character_lock.head_leaf_allowed must be false.")

    hook = str(data.get("opening_hook") or "").strip()
    if not hook or len(hook.split()) > 12:
        errors.append("opening_hook must be non-empty and 12 words or fewer.")

    if data.get("track") == "weird_rules":
        pauses = re.findall(r"\[pause\s+0\.4s\]", str(data.get("narration_directed") or ""), flags=re.IGNORECASE)
        if len(pauses) != 1:
            errors.append(f"weird_rules narration_directed must have exactly one [pause 0.4s] beat (found {len(pauses)}).")

    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not (3 <= len(scenes) <= 8):
        errors.append("scenes must be an array with 3 to 8 shots.")
        return errors

    prev_sig: tuple[str, str] | None = None
    total_duration = 0.0
    for idx, scene in enumerate(scenes, start=1):
        sid = scene.get("id", f"scene-{idx}")
        if not isinstance(scene, dict):
            errors.append(f"{sid}: scene entry must be an object.")
            continue

        dur = scene.get("duration_sec")
        if not isinstance(dur, (int, float)) or not (1.5 <= dur <= 30):
            errors.append(f"{sid}: duration_sec must be between 1.5 and 30.")
        else:
            total_duration += float(dur)

        # Reject accidental head-leaf instructions inside any scene text
        blob = json.dumps(scene)
        if FORBIDDEN_HEAD_WORDS.search(blob):
            errors.append(f"{sid}: forbidden head leaf description detected.")

        # Dynamic camera rotation & bounded drift
        cam = scene.get("camera") or {}
        sig = (str(cam.get("framing", "")).strip().lower(), str(cam.get("angle", "")).strip().lower())
        if not sig[0] or not sig[1]:
            errors.append(f"{sid}: camera.framing and camera.angle are required.")
        elif prev_sig == sig:
            errors.append(f"{sid}: camera repeats identical framing+angle as previous scene ({sig}).")
        prev_sig = sig

        fov = cam.get("fov")
        if not isinstance(fov, (int, float)) or not (24 <= fov <= 65):
            errors.append(f"{sid}: camera.fov must be in [24, 65].")
        drift = cam.get("drift_amplitude")
        if not isinstance(drift, (int, float)) or not (0.0 <= drift <= 0.15):
            errors.append(f"{sid}: camera.drift_amplitude must be bounded in [0, 0.15].")

        # Kiggy 2.5D LitCard grounding & contact shadow
        act = scene.get("character_acting") or {}
        if act.get("actor") != "Kiggy":
            errors.append(f"{sid}: character_acting.actor must be 'Kiggy'.")
        if act.get("contact_shadow") is not True:
            errors.append(f"{sid}: character_acting.contact_shadow must be true.")
        kpos = act.get("position")
        if not isinstance(kpos, list) or len(kpos) != 3 or abs(float(kpos[1])) > 0.05:
            errors.append(f"{sid}: Kiggy must be grounded near y=0 (position [x, 0, z]).")

        # Parallax layer depth ordering (foreground > midground > background in Z toward camera)
        pl = scene.get("parallax_layers") or {}
        try:
            fz, mz, bz = float(pl["foreground_z"]), float(pl["midground_z"]), float(pl["background_z"])
            if not (fz > mz > bz):
                errors.append(f"{sid}: parallax_layers must satisfy foreground_z > midground_z > background_z.")
        except (KeyError, TypeError, ValueError):
            errors.append(f"{sid}: parallax_layers requires numeric foreground_z, midground_z, background_z.")

        # Safe caption zone
        safe_b = scene.get("captions_safe_bottom_px", 0)
        if not isinstance(safe_b, (int, float)) or safe_b < 380:
            errors.append(f"{sid}: captions_safe_bottom_px must be >= 380.")

        # Palette validation
        env = scene.get("environment") or {}
        palette = env.get("palette") or []
        if len(palette) < 3 or not all(isinstance(c, str) and HEX_COLOR.match(c) for c in palette):
            errors.append(f"{sid}: environment.palette must contain >= 3 valid #RRGGBB colors.")

        # Dual asset pipeline validation: single provider per asset_id, no overlaps on Kiggy
        assets = scene.get("assets") or []
        if not isinstance(assets, list) or not assets:
            errors.append(f"{sid}: assets must be a non-empty list.")
        seen_ids: dict[str, str] = {}
        for asset in assets:
            aid = str(asset.get("asset_id") or "").strip()
            prov = str(asset.get("provider") or "").strip()
            if not aid:
                errors.append(f"{sid}: asset missing asset_id.")
                continue
            if prov not in ALLOWED_PROVIDERS:
                errors.append(f"{sid}/{aid}: provider must be one of {sorted(ALLOWED_PROVIDERS)}.")
            if aid in seen_ids:
                errors.append(f"{sid}/{aid}: duplicate asset_id in same scene (routed more than once).")
            seen_ids[aid] = prov
            pos = asset.get("position")
            if not isinstance(pos, list) or len(pos) != 3:
                errors.append(f"{sid}/{aid}: position must be [x, y, z].")
                continue
            if asset.get("grounded") is True and abs(float(pos[1])) > 0.05:
                errors.append(f"{sid}/{aid}: grounded asset must rest at y=0 (got y={pos[1]}).")
            if prov == "provider_a_3d" and isinstance(kpos, list) and len(kpos) == 3:
                dist_xz = math.hypot(float(pos[0]) - float(kpos[0]), float(pos[2]) - float(kpos[2]))
                if dist_xz < 0.45 and abs(float(pos[1]) - float(kpos[1])) < 1.2:
                    errors.append(f"{sid}/{aid}: 3D prop collides with Kiggy (xz distance={dist_xz:.2f} < 0.45).")

    if not (12.0 <= total_duration <= 130.0):
        errors.append(f"Total episode duration {total_duration:.1f}s is outside Shorts bounds [12, 130].")

    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("episode_json", help="Path to episode JSON conforming to scene_contract.schema.json")
    args = ap.parse_args()
    path = Path(args.episode_json)
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_episode(data)
    if errors:
        print(f"INVALID ({len(errors)} errors) in {path}:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print(f"VALID: {path} ({len(data['scenes'])} scenes, track={data['track']}, slot={data['schedule_slot_ist']} IST)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
