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

REFERENCE_AWARE_VISUAL_RULES = (
    "Use the eight owner-supplied videos as creative references only; do not claim frame analysis unless decoded. "
    "Preserve the approved stylized animated 2.5D/3D character treatment and spatial depth. Each shot needs a "
    "story-specific environment with foreground, midground, far background, ground/sky or ceiling, two landmarks, "
    "materials, texture scale and atmospheric perspective. Author lighting per shot: motivated key source/direction, "
    "fill colour/intensity, rim/backlight, practical lights, shadow direction/softness, contrast and atmosphere. "
    "Choose palette and colour temperature for the emotional beat; never reuse one global lighting preset. "
    "Keep faces, hands and story-critical props readable. Specify camera angle and movement that reveals information. "
    "Use physically motivated environmental motion only. Never copy reference footage, dialogue, characters, "
    "shot sequences or exact compositions."
)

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


REFERENCE_VIDEO_GUIDE_PATH = Path(__file__).resolve().parents[1] / "references" / "videos" / "REFERENCE_STYLE_GUIDE.md"
REFERENCE_VIDEO_FILES = [
    f"references/videos/{index}.mp4" for index in range(1, 9)
]

REFERENCE_VIDEO_STYLE = (
    REFERENCE_VIDEO_GUIDE_PATH.read_text(encoding="utf-8")[:9000]
    if REFERENCE_VIDEO_GUIDE_PATH.exists()
    else "WARN: owner reference-video style guide is missing; use the existing scene-specific visual contract."
)

STYLE_LOCK = (
    "master-animated-shorts visual style: crisp ink-outlined 2.5D rounded-bean LitCard characters "
    "(draw.ts + rimcard.tsx + lightkit.tsx) inside richly textured, layered procedural 3D environments "
    "inspired by master-animated-shorts/references/nature/img/ (stylized oak/olive foliage, cloud sky, "
    "weathered surfaces, warm key + blue-violet shadows, strong rim lighting); build architectural, "
    "industrial, furniture, landscape, mechanical, and science props using Google three-live parametric "
    "domain kits (third_party/google-three-live/three-live/src/kit-*.ts); vertical 9:16 safe composition; "
    "never blocky cube avatars, never photorealistic humans, never flat unlit backdrops"
)

THREE_LIVE_ROOT = "third_party/google-three-live/three-live/src"
REFERENCE_ASSETS = {
    "skill_doc": "master-animated-shorts/SKILL.md",
    "nature_guide": "master-animated-shorts/references/nature/NATURE.md",
    "nature_images": [
        "master-animated-shorts/references/nature/img/new_grass.jpg",
        "master-animated-shorts/references/nature/img/new_sky_clouds.jpg",
        "master-animated-shorts/references/nature/img/new_tree_oak.jpg",
        "master-animated-shorts/references/nature/img/new_tree_oak_autumn.jpg",
        "master-animated-shorts/references/nature/img/new_tree_oak_golden_hour.jpg",
        "master-animated-shorts/references/nature/img/new_tree_oak_overcast.jpg",
        "master-animated-shorts/references/nature/img/new_tree_olive_corsica.jpg",
        "master-animated-shorts/references/nature/img/new_wide_all.jpg",
        "master-animated-shorts/references/nature/img/trees_by_environment.jpg",
    ],
    "lighting_guide": "master-animated-shorts/references/light-kit/LIGHT.md",
    "acting_guide": "master-animated-shorts/references/acting/ACTING.md",
    "motion_guide": "master-animated-shorts/references/acting/LOOK_MOTION.md",
    "three_live_docs": "third_party/google-three-live/docs/kits-gallery.md",
}

KIT_RULES: list[tuple[tuple[str, ...], str]] = [
    (("tree", "grass", "hill", "forest", "garden", "park", "outdoor", "mountain", "cloud", "sky", "fairway", "ocean", "sea", "coast", "harbor"), "kit-landscape.ts"),
    (("gear", "bolt", "hinge", "bearing", "wheel", "axle", "piston", "valve", "spring", "chain", "anchor", "pulley", "lever", "screw", "engine", "turbine"), "kit-mechanical.ts"),
    (("mirror", "lens", "prism", "flask", "beaker", "magnet", "pendulum", "atom", "circuit", "sensor", "meter", "gauge", "lab", "wind tunnel", "beam", "wave"), "kit-science.ts"),
    (("pipe", "duct", "scaffold", "truss", "girder", "conveyor", "tank", "factory", "warehouse", "steel", "crane", "ramp", "bridge", "rail"), "kit-industrial.ts"),
    (("desk", "chair", "table", "shelf", "cabinet", "bench", "lamp", "sofa", "bed", "bookcase", "counter", "stool", "drawer"), "kit-furniture.ts"),
    (("room", "hall", "office", "classroom", "corridor", "station", "interior", "wall", "ceiling", "floor", "door", "window", "curtain", "plaque", "sign"), "kit-interior.ts"),
    (("building", "house", "tower", "skyscraper", "castle", "arch", "pillar", "column", "roof", "street", "city", "town", "village", "airport", "hangar", "lighthouse"), "kit-architecture.ts"),
]


def recommend_three_live_kit(kind: str, description: str) -> str:
    low = (description or "").lower()
    if kind == "character":
        return "episodes/ep01-golf-dimples/src/draw.ts (LitCard)"
    for keywords, kit_file in KIT_RULES:
        if any(k in low for k in keywords):
            return f"{THREE_LIVE_ROOT}/{kit_file}"
    return f"{THREE_LIVE_ROOT}/{'kit-architecture.ts' if kind == 'background' else 'kit-mechanical.ts'}"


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
    kit_ref = recommend_three_live_kit(kind, " ".join(fields))
    scene_direction = " ".join(filter(None, [
        text(shot.get("environment")), text(shot.get("environment_description")),
        text(shot.get("lighting")), text(shot.get("lighting_design")),
        text(shot.get("color_palette")), text(shot.get("atmosphere")),
        text(shot.get("camera_lighting_notes")),
    ]))
    return " ".join(filter(None, [
        f"Episode: {title}. Shot action: {visual}. Camera: {camera}.",
        f"Asset type: {kind}.", " ".join(fields),
        f"Shot-specific environment, lighting and palette: {scene_direction}.",
        f"Shot animation: {motion}.",
        "Owner reference set: " + ", ".join(REFERENCE_VIDEO_FILES) + ". Paths are creative references only; never reuse footage or exact compositions.",
        REFERENCE_AWARE_VISUAL_RULES, ASSET_PROMPT_RULES, STYLE_LOCK,
        "OWNER-SUPPLIED REFERENCE VIDEO DIRECTION (MANDATORY):", REFERENCE_VIDEO_STYLE,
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
            bg_name = text(bg.get("description"))[:120] or f"Shot {index} environment"
            assets.append({
                "asset_id": f"shot-{index:02d}-environment",
                "kind": "background",
                "name": bg_name,
                "three_live_kit": recommend_three_live_kit("background", bg_name + " " + text(bg.get("architecture_and_landmarks"))),
                "prompt": asset_prompt("background", bg, shot, title),
            })
        for ci, char in enumerate(chars, start=1):
            if not isinstance(char, dict):
                continue
            c_name = text(char.get("name_or_role")) or f"Character {ci}"
            assets.append({
                "asset_id": text(char.get("asset_id")) or f"shot-{index:02d}-character-{ci:02d}",
                "kind": "character",
                "name": c_name,
                "three_live_kit": recommend_three_live_kit("character", c_name),
                "prompt": asset_prompt("character", char, shot, title),
            })
        for oi, obj in enumerate(objects, start=1):
            if not isinstance(obj, dict):
                continue
            o_name = text(obj.get("name")) or f"Object {oi}"
            assets.append({
                "asset_id": text(obj.get("asset_id")) or f"shot-{index:02d}-object-{oi:02d}",
                "kind": "object",
                "name": o_name,
                "three_live_kit": recommend_three_live_kit("object", o_name + " " + text(obj.get("shape_and_details"))),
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
        "generation_mode": "local_procedural_3d_three_live_litcard",
        "external_image_api_calls": 0,
        "asset_toolkit": "google/three-live (vendored parametric domain kits, Apache-2.0)",
        "reference_assets": REFERENCE_ASSETS,
        "owner_reference_videos": REFERENCE_VIDEO_FILES,
        "owner_reference_style_guide": "references/videos/REFERENCE_STYLE_GUIDE.md",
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
