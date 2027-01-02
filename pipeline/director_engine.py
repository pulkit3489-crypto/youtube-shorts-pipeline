#!/usr/bin/env python3
"""Unified Director Engine + Dynamic Camera Planner + 2.5D/3D Asset Arranger.

Combines:
- Stickman-Video-Director beat-planning & causal storytelling discipline (MIT)
- CharAI acting/gait/expression/lip-sync cues for locked 2.5D LitCard Kiggy (Apache-2.0 engine)
- Explainer-Video 3D layered environment & lighting metadata (MIT)
- ToonFlow 9:16 safe-zone & 2D FX/overlay routing (MIT)
- Clean-room bounded continuous camera drift & parallax/contact safety rules
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

CAMERA_SEQUENCE = [
    {"framing": "wide_establishing", "angle": "low_angle_three_quarter", "move": "slow_push_in", "fov": 44, "drift_amplitude": 0.04},
    {"framing": "medium_action", "angle": "eye_level_left_profile", "move": "track_lateral", "fov": 40, "drift_amplitude": 0.035},
    {"framing": "macro_closeup", "angle": "over_shoulder_high", "move": "controlled_dolly_in", "fov": 34, "drift_amplitude": 0.025},
    {"framing": "full_body_reveal", "angle": "overhead_diagonal", "move": "gentle_arc_orbit", "fov": 46, "drift_amplitude": 0.045},
    {"framing": "medium_payoff", "angle": "reverse_three_quarter", "move": "pull_back_settle", "fov": 40, "drift_amplitude": 0.03},
]

TRACK_SCHEDULES = {
    "physics": "09:30",
    "weird_rules": "19:30",
}

ENV_PRESETS = {
    "physics": {
        "preset": "harbor_wind_lab",
        "ground_material": "weathered_timber_and_slate",
        "palette": ["#2E5E8A", "#C98D57", "#1F2B3D"],
        "ambient_motion": ["drifting_sea_mist", "rippling_water", "subtle_wind_pennants"],
        "mood": "curious",
    },
    "weird_rules": {
        "preset": "twilight_market_courtyard",
        "ground_material": "damp_cobblestone_slate",
        "palette": ["#22304A", "#E09A4A", "#4A3A5C"],
        "ambient_motion": ["flickering_warm_lanterns", "drifting_dust_motes", "swaying_bunting"],
        "mood": "thriller",
    },
}


def arrange_props_collision_free(
    kiggy_pos: list[float],
    prop_specs: list[dict],
    min_clearance: float = 0.72,
) -> list[dict]:
    """Deterministically arrange grounded 3D props around Kiggy with zero collision."""
    arranged: list[dict] = []
    placed_xz: list[tuple[float, float]] = [(kiggy_pos[0], kiggy_pos[2])]
    candidates = [
        (-1.25, -0.55),
        (1.25, -0.45),
        (-1.85, -1.65),
        (1.75, -1.55),
        (0.0, -2.15),
        (-0.85, -2.45),
    ]
    cand_idx = 0
    for spec in prop_specs:
        item = dict(spec)
        if item.get("provider") == "provider_b_2d":
            # 2D overlays/FX sit on their designated layer plane without 3D floor collision.
            item.setdefault("position", [0.0, 0.0, -3.5])
            item.setdefault("grounded", False)
            arranged.append(item)
            continue

        chosen = None
        while cand_idx < len(candidates):
            cx, cz = candidates[cand_idx]
            cand_idx += 1
            if all(math.hypot(cx - px, cz - pz) >= min_clearance for px, pz in placed_xz):
                chosen = (cx, cz)
                break
        if chosen is None:
            angle = len(arranged) * 1.15
            chosen = (round(math.cos(angle) * 2.2, 2), round(-1.8 - abs(math.sin(angle)) * 1.4, 2))
        placed_xz.append(chosen)
        item["position"] = [chosen[0], 0.0, chosen[1]]
        item["grounded"] = True
        arranged.append(item)
    return arranged


def build_kiggy_lock() -> dict:
    return {
        "name": "Kiggy",
        "render_mode": "2.5d_litcard",
        "reference_image": "assets/references/kiggy_reference.jpg",
        "head_leaf_allowed": False,
        "jacket_colors": ["#1E6B38", "#F5F4EE", "#83BE3F"],
        "hair_rule": "Match assets/references/kiggy_reference.jpg spiky golden-blonde silhouette; no leaf on head or cap.",
    }


def generate_episode(track: str = "physics", topic: str = "") -> dict:
    """Build a fully structured, dynamic 5-shot 9:16 episode using both asset providers."""
    if track not in TRACK_SCHEDULES:
        raise ValueError(f"Unsupported track '{track}'; choose physics or weird_rules.")

    env = ENV_PRESETS[track]
    if track == "physics":
        ep_id = "proof-physics-dimples"
        title = "Ugly Speed ⛳"
        hook = "He hammered twenty dents into a brand-new golf ball."
        beats = [
            ("hook", 12.0, "He hammered twenty dents into a brand-new golf ball. Everyone laughed at the workshop edge, watching the shiny rival ball sit spotless beside it.", "hammer_impact", "determined", "metal_ping"),
            ("escalation", 13.0, "The sleek smooth ball looked faster in every test. Kiggy promised his dented version would beat it in real wind, not on paper.", "point_forward", "smug", "wind_rise"),
            ("clue", 12.5, "Up close in the airflow rig, smooth edges threw off a huge dragging wake behind the ball. Tiny dents pulled fast air close around the curve.", "lean_inspect", "curious", "airflow_whoosh"),
            ("reveal", 14.0, "The wind tunnel spiked to full speed. The smooth ball stalled early while Kiggy's rough ball sliced clean past the marker line.", "step_back_awe", "shock", "gust_burst"),
            ("payoff", 12.5, "Rough skin shrinks the drag pocket behind the ball. Looks completely stupid. Flies way farther.", "shrug_grin", "happy", "warm_chime"),
        ]
        directed = (
            "[curious] He hammered twenty dents into a brand-new golf ball. Everyone laughed at the workshop edge, watching the shiny rival ball sit spotless beside it. "
            "The sleek smooth ball looked faster in every test. Kiggy promised his dented version would beat it in real wind, not on paper. "
            "Up close in the airflow rig, smooth edges threw off a huge dragging wake behind the ball. Tiny dents pulled fast air close around the curve. "
            "[pause 0.4s] [surprised] The wind tunnel spiked to full speed. The smooth ball stalled early while Kiggy's rough ball sliced clean past the marker line. "
            "[warm] Rough skin shrinks the drag pocket behind the ball. Looks completely stupid. Flies way farther."
        )
        hero_prop = "dented_golf_ball_rig"
    else:
        ep_id = "proof-weird-echo-toll"
        title = "Echo Toll 🔔"
        hook = "Every echo in this market costs one silver coin."
        beats = [
            ("hook", 14.0, "Every echo in this market costs one silver coin. The collector slammed the ledger shut as Kiggy's shout bounced twice off the stone arch.", "startled_turn", "shock", "coin_clink"),
            ("escalation", 15.0, "His rival whispered into velvet cloth to cheat the fee, while Kiggy had to warn the lantern keeper across the wide courtyard before the storm bell rang.", "hurried_gesture", "worried", "distant_thunder"),
            ("clue", 14.0, "Trying to cover his mouth failed when the bell tower echoed his bootsteps instead. Then Kiggy noticed the rain barrels lining the wet alley stayed completely silent.", "kneel_inspect", "curious", "water_drip"),
            ("reveal", 15.5, "With one second left on the bell, Kiggy tapped his lantern twice across the silent puddles instead of shouting a single word. The keeper caught the flash immediately.", "raise_lantern", "focused", "lantern_click"),
            ("payoff", 13.5, "Zero echoes. Zero coins paid. The collector stared at an empty ledger while Kiggy smiled in the rain.", "calm_smirk", "happy", "soft_rain"),
        ]
        directed = (
            "[tense] Every echo in this market costs one silver coin. The collector slammed the ledger shut as Kiggy's shout bounced twice off the stone arch. "
            "His rival whispered into velvet cloth to cheat the fee, while Kiggy had to warn the lantern keeper across the wide courtyard before the storm bell rang. "
            "Trying to cover his mouth failed when the bell tower echoed his bootsteps instead. Then Kiggy noticed the rain barrels lining the wet alley stayed completely silent. "
            "[pause 0.4s] [determined] With one second left on the bell, Kiggy tapped his lantern twice across the silent puddles instead of shouting a single word. The keeper caught the flash immediately. "
            "[calm] Zero echoes. Zero coins paid. The collector stared at an empty ledger while Kiggy smiled in the rain."
        )
        hero_prop = "brass_echo_bell"

    if topic:
        title = topic.strip()[:40]

    scenes = []
    plain_parts = []
    for idx, (beat_name, dur, text, pose, expr, sfx) in enumerate(beats):
        plain_parts.append(text)
        cam = dict(CAMERA_SEQUENCE[idx % len(CAMERA_SEQUENCE)])
        kiggy_pos = [0.0 if idx % 2 == 0 else -0.35, 0.0, 0.0]
        raw_assets = [
            {
                "asset_id": f"{hero_prop}_{idx + 1}",
                "kind": "hero_prop_3d",
                "provider": "provider_a_3d",
                "prefer_blender_glb": idx in (0, 3),
                "scale": 1.0,
                "spec": f"Primary grounded 3D hero prop for {beat_name} beat",
            },
            {
                "asset_id": f"stage_cluster_{idx + 1}",
                "kind": "environment_props_3d",
                "provider": "provider_a_3d",
                "scale": 1.15,
                "spec": f"Layered midground set dressing matching {env['preset']}",
            },
            {
                "asset_id": f"fx_overlay_{idx + 1}",
                "kind": "vector_fx_2d",
                "provider": "provider_b_2d",
                "scale": 1.0,
                "spec": f"ToonFlow deterministic 2D graphic accent / speed cue for {beat_name}",
            },
        ]
        if idx == 0:
            raw_assets.append({
                "asset_id": "hook_accent_plate",
                "kind": "backdrop_plate",
                "provider": "provider_b_2d",
                "scale": 1.0,
                "spec": "Optional atmospheric accent plate (procedural $0 default)",
            })
        scenes.append({
            "id": f"S0{idx + 1}_{beat_name}",
            "duration_sec": dur,
            "beat": beat_name,
            "narration": text,
            "environment": {
                "preset": env["preset"],
                "ground_material": env["ground_material"],
                "palette": env["palette"],
                "ambient_motion": env["ambient_motion"],
            },
            "camera": cam,
            "character_acting": {
                "actor": "Kiggy",
                "position": kiggy_pos,
                "pose": pose,
                "expression": expr,
                "acting_engine": "charai_apache2",
                "contact_shadow": True,
            },
            "npc_contrast": {
                "role": "rival" if idx < 4 else "witness",
                "palette": ["#5E4352", "#8E7F74"],
                "must_differ_from_kiggy": True,
            },
            "assets": arrange_props_collision_free(kiggy_pos, raw_assets),
            "lighting": {
                "key_color": "#FFD7A3" if track == "physics" else "#FFB76B",
                "fill_color": "#6D94C5" if track == "physics" else "#4C608A",
                "rim_strength": 0.45 if track == "physics" else 1.2,
                "shadows": "soft_grounded",
            },
            "parallax_layers": {
                "foreground_z": 1.8,
                "midground_z": 0.0,
                "background_z": -12.0,
            },
            "captions_safe_bottom_px": 460,
            "audio_cues": {
                "sfx": sfx,
                "music_ducking_db": -14,
                "silence_beat_before": (beat_name == "reveal"),
            },
        })

    return {
        "episode_id": ep_id,
        "track": track,
        "title": title,
        "aspect_ratio": "9:16",
        "fps": 30,
        "resolution": {"width": 1080, "height": 1920},
        "schedule_slot_ist": TRACK_SCHEDULES[track],
        "character_lock": build_kiggy_lock(),
        "opening_hook": hook,
        "narration_plain": " ".join(plain_parts),
        "narration_directed": directed,
        "music_mood": env["mood"],
        "scenes": scenes,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--track", choices=("physics", "weird_rules"), default="physics")
    ap.add_argument("--topic", default="")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    episode = generate_episode(track=args.track, topic=args.topic)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(episode, indent=2), encoding="utf-8")
    print(f"Generated {out_path} (track={args.track}, slot={episode['schedule_slot_ist']} IST, scenes={len(episode['scenes'])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
