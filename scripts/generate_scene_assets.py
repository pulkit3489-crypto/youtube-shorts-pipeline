#!/usr/bin/env python3
"""Build a deterministic per-shot asset-generation plan from episode.json.

This stage is intentionally local and free: it does not call paid image APIs.
The Remotion/Three.js renderer consumes the same shot specifications to build
procedural 3D props, textured materials, layered sets and animation.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

ASSET_PROMPT_RULES = (
    "Build a distinct, story-specific scene asset, never a generic reusable backdrop. "
    "Preserve stable asset identity, proportions, palette and material language across shots. "
    "Describe visible geometry and spatial placement rather than mood-only adjectives. "
    "Separate foreground, midground and far background with real occlusion and parallax depth. "
    "Use motivated environmental motion only: specify what moves, direction, speed and cause; "
    "rigid architecture stays still. Make the active prop and character interaction readable in a phone-sized vertical frame. "
    "Do not invent extra props, text, signs, people or scenery not required by the shot. "
    "Avoid repeating the same camera composition in adjacent shots; vary framing and viewpoint to reveal new information. "
)


STYLE_LOCK = (
    "polished stylized Roblox-like 3D/2.5D animation; readable bevelled geometry; "
    "physically based material response; detailed surface microtexture; cinematic depth; "
    "soft contact shadows; coherent art direction; vertical 9:16 safe composition; "
    "not photorealistic humans; never flat cardboard cut-outs"
)


def text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return "; ".join(text(x) for x in value if text(x))
    return str(value).strip()


def asset_prompt(kind: str, item: dict, shot: dict, title: str) -> str:
    visual = text(shot.get("visual"))
    camera = text(shot.get("camera"))
    animation = shot.get("animation") or {}
    beats = animation.get("beats") or []
    motion = " | ".join(
        " ".join(filter(None, [
            text(b.get("subject_asset_id")), text(b.get("movement")),
            text(b.get("duration_and_easing")), text(b.get("secondary_motion")),
            text(b.get("physics_and_contact")),
        ]))
        for b in beats if isinstance(b, dict)
    )
    if kind == "background":
        fields = [
            text(item.get("description")), text(item.get("style")),
            text(item.get("architecture_and_landmarks")),
            text(item.get("depth_layers_and_details")),
            text(item.get("materials_and_textures")),
            text(item.get("lighting")), text(item.get("environmental_motion")),
        ]
    elif kind == "character":
        fields = [
            text(item.get("name_or_role")), text(item.get("appearance_and_proportions")),
            text(item.get("clothing_and_colors")), text(item.get("surface_texture")),
            text(item.get("pose_and_expression")), text(item.get("screen_position")),
            text(item.get("rig_and_animation")),
        ]
    else:
        fields = [
            text(item.get("name")), text(item.get("asset_type")),
            text(item.get("shape_and_details")), text(item.get("geometry_and_construction")),
            text(item.get("materials_and_textures")), text(item.get("surface_microdetail")),
            text(item.get("wear_and_damage")), text(item.get("optics_and_reflections")),
            text(item.get("interaction_mechanics")), text(item.get("scale_and_position")),
            text(item.get("condition_or_motion")), text(item.get("animation")),
        ]
    return " ".join(filter(None, [
        f"Episode: {title}. Shot action: {visual}. Camera: {camera}.",
        f"Asset type: {kind}.", " ".join(fields),
        f"Shot animation: {motion}.", ASSET_PROMPT_RULES, STYLE_LOCK,
    ]))


def build_plan(ep: dict) -> dict:
    title = text(ep.get("title")) or "Untitled episode"
    shots = ep.get("shots") if isinstance(ep.get("shots"), list) else []
    plan_shots = []
    total_assets = 0
    for index, shot in enumerate(shots, start=1):
        if not isinstance(shot, dict):
            continue
        spec = shot.get("asset_specifications") or {}
        bg = spec.get("background") if isinstance(spec.get("background"), dict) else {}
        chars = spec.get("characters") if isinstance(spec.get("characters"), list) else []
        objects = spec.get("objects") if isinstance(spec.get("objects"), list) else []
        assets = []
        if bg:
            assets.append({
                "asset_id": f"shot-{index:02d}-environment",
                "kind": "background",
                "name": text(bg.get("description"))[:120] or f"Shot {index} environment",
                "prompt": asset_prompt("background", bg, shot, title),
            })
        for ci, char in enumerate(chars, start=1):
            if not isinstance(char, dict):
                continue
            assets.append({
                "asset_id": text(char.get("asset_id")) or f"shot-{index:02d}-character-{ci:02d}",
                "kind": "character",
                "name": text(char.get("name_or_role")) or f"Character {ci}",
                "prompt": asset_prompt("character", char, shot, title),
            })
        for oi, obj in enumerate(objects, start=1):
            if not isinstance(obj, dict):
                continue
            assets.append({
                "asset_id": text(obj.get("asset_id")) or f"shot-{index:02d}-object-{oi:02d}",
                "kind": "object",
                "name": text(obj.get("name")) or f"Object {oi}",
                "prompt": asset_prompt("object", obj, shot, title),
            })
        expected = shot.get("asset_count")
        if not isinstance(expected, int) or expected < len(assets):
            expected = len(assets)
        total_assets += len(assets)
        plan_shots.append({
            "shot": shot.get("shot", index),
            "timestamp": text(shot.get("timestamp")),
            "visual": text(shot.get("visual")),
            "camera": text(shot.get("camera")),
            "asset_count_declared": expected,
            "asset_count_planned": len(assets),
            "animation": shot.get("animation") or {"beats": []},
            "sound_design": shot.get("sound_design") or {},
            "assets": assets,
        })
    return {
        "episode_id": text(ep.get("id")),
        "title": title,
        "generation_mode": "local_procedural_3d",
        "external_image_api_calls": 0,
        "shot_count": len(plan_shots),
        "total_assets_planned": total_assets,
        "shots": plan_shots,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episode-json", required=True)
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    episode_path = Path(args.episode_json)
    output_dir = Path(args.out_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    if not episode_path.exists():
        raise SystemExit(f"Episode JSON not found: {episode_path}")
    episode = json.loads(episode_path.read_text(encoding="utf-8"))
    plan = build_plan(episode)
    target = output_dir / "asset_generation_plan.json"
    target.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Built local 3D asset plan: {plan['shot_count']} shots, "
        f"{plan['total_assets_planned']} individually described assets; "
        "zero external image API calls.",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
