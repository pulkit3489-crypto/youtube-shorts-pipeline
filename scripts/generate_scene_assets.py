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
    "Build a distinct, story-specific animated 3D environment for every location; never reuse a generic flat backdrop. "
    "Use the inherited measured visual bible in references/creative-style/STYLE_BIBLE.md and all seven reports in references/creative-style/reports/ as the mandatory visual contract. "
    "Render simple, expressive, flat-colour 2D toon characters with dark plum hand-drawn outlines inside richly painted, saturated 3D environments; characters must receive scene lighting and cast grounded contact shadows. "
    "Construct three clearly separated depth planes: foreground framing/occluders, readable midground action, and atmospheric far background; use real perspective, occlusion, parallax and selective depth of field. "
    "Paint materials as deliberate colour fields with fine, narrow seams and restrained micro-detail; avoid noisy procedural grain, oversized repeated patterns, muddy dark materials, flat clouds and black crushed surfaces. "
    "Use a motivated warm key light, cool blue-violet shadow family, bright readable horizon, atmospheric depth and story-driven lighting changes. "
    "Animate environmental elements that should move: leaves and branches respond to wind, grass bends, water ripples and flows, smoke/dust drifts, machinery moves only when mechanically driven; specify direction, speed, amplitude and cause. "
    "Camera must be continuously alive but controlled: slow push-ins during holds, smooth symmetric glides, motivated pans and cranes, occasional short impact kicks; no abrupt 3-frame camera snaps, no random handheld float, and no static dead holds. "
    "Vary shot scale, height, angle, foreground framing and subject placement across adjacent shots while preserving geography and screen direction. "
    "Make the active prop, character action and physical cause-and-effect unmistakable in a phone-sized vertical frame. "
    "Frame every spoken hero object large, lit, and unobstructed; protect full character headroom (never crop the top of the head) and anchor grounded two-layer contact shadows directly on the y=0 floor plane so characters never float. "
    "Never leave any shot viewing an empty flat gradient void—every shot stage must render a complete textured floor, foreground framing, midground landmarks, and atmospheric horizon. "
    "Do not invent text, signs, labels, extra props or scenery not required by the shot. "
)


REFERENCE_VIDEO_GUIDE_PATH = Path(__file__).resolve().parents[1] / "references" / "creative-style" / "STYLE_BIBLE.md"
REFERENCE_VIDEO_FILES = [
    f"references/videos/{index}.mp4" for index in range(1, 9)
]

REFERENCE_VIDEO_STYLE = (
    REFERENCE_VIDEO_GUIDE_PATH.read_text(encoding="utf-8")[:9000]
    if REFERENCE_VIDEO_GUIDE_PATH.exists()
    else "WARN: owner reference-video style guide is missing; use the existing scene-specific visual contract."
)

STYLE_LOCK = (
    "Inherited cartoon-3D visual direction: flat expressive 2D character cards with clean dark-plum ink "
    "and readable silhouettes, integrated into richly painted 3D environments with strong perspective, "
    "layered foreground/midground/background, atmospheric depth, hand-painted colour-field materials, "
    "warm motivated key light and cool blue-violet shadows. Follow references/creative-style/STYLE_BIBLE.md "
    "and references/creative-style/reports/{motion,depth,textures,characters,lighting,outlines,grade}.md. "
    "Use the existing Three.js/Remotion scene system for environments and characters, and the mandatory "
    "headless Blender stage for exportable story-specific hero props; do not introduce paid image/video services "
    "or large downloaded asset packs. Keep vertical 9:16 framing. "
    "Never use photorealistic humans, generic flat backdrops, static poster-like scenes, or decorative signboards."
)

THREE_LIVE_ROOT = "third_party/google-three-live/three-live/src"
ASSET_LIBRARY_CATALOG_PATH = Path(__file__).resolve().parents[1] / "assets" / "asset_library_catalog.json"
ASSET_LIBRARY_CATALOG = json.loads(ASSET_LIBRARY_CATALOG_PATH.read_text(encoding="utf-8")) if ASSET_LIBRARY_CATALOG_PATH.exists() else {"packs": []}

def select_asset_library(kind: str, description: str, preferred_pack: str = "") -> dict:
    """Choose a style-compatible, openly licensed asset pack by semantic scene intent."""
    low = (description or "").casefold()
    scored = []
    for pack in ASSET_LIBRARY_CATALOG.get("packs", []):
        if kind not in pack.get("kinds", []):
            continue
        if preferred_pack and preferred_pack.casefold() in {str(pack.get("pack_id", "")).casefold(), str(pack.get("name", "")).casefold()}:
            return {key: pack.get(key) for key in ("pack_id", "name", "source", "license", "style", "asset_count", "url")}
        score = sum(1 for word in pack.get("keywords", []) if word.casefold() in low)
        if score:
            scored.append((score, pack))
    if not scored:
        return {"pack_id": "three-live-procedural", "source": THREE_LIVE_ROOT, "license": "Apache-2.0", "selection": "built-in semantic kit; no external model matched"}
    pack = sorted(scored, key=lambda item: (-item[0], item[1].get("pack_id", "")))[0][1]
    return {key: pack.get(key) for key in ("pack_id", "name", "source", "license", "style", "asset_count", "url")}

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
    return " ".join(filter(None, [
        f"Episode: {title}. Shot action: {visual}. Camera: {camera}.",
        f"Asset type: {kind}.", " ".join(fields), f"Preferred compatible model library: {json.dumps(select_asset_library(kind, ' '.join(fields)), ensure_ascii=False)}. Use a real model from this pack when installed; otherwise use the matching built-in semantic kit. Never invent filenames or substitute generic cubes.",
        f"Shot animation: {motion}.", "Use these owner-supplied MP4s as creative references when available: " + ", ".join(REFERENCE_VIDEO_FILES) + ". Do not copy their footage or exact compositions.", ASSET_PROMPT_RULES, STYLE_LOCK, "OWNER-SUPPLIED REFERENCE VIDEO DIRECTION (MANDATORY):", REFERENCE_VIDEO_STYLE,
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
                "asset_library": select_asset_library("background", bg_name + " " + text(bg.get("architecture_and_landmarks"))),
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
                "asset_library": select_asset_library("character", c_name + " " + text(char.get("style"))),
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
                "asset_library": select_asset_library("object", o_name + " " + text(obj.get("shape_and_details")) + " " + text(obj.get("asset_type")), text(obj.get("preferred_library_pack"))),
                "preferred_model_search_terms": obj.get("preferred_model_search_terms") or [o_name],
                "reuse_existing_asset_id": text(obj.get("reuse_existing_asset_id")),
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
        "asset_toolkit": "Remotion/Three.js native semantic props + google/three-live vendored domain kits (Apache-2.0); optional Maobao 2.5D layered-scene renderer",
        "asset_library_catalog": ASSET_LIBRARY_CATALOG,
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
