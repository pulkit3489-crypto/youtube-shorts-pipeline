#!/usr/bin/env python3
"""Dual-provider asset router retaining BOTH asset generation pipelines.

- Provider A (`provider_a_3d`): Explainer-Video Three.js procedural 3D runtime
  plus optional grounded Blender `.glb` hero-prop worker (`scripts/generate_blender_assets.py`).
- Provider B (`provider_b_2d`): ToonFlow procedural 2D vector/FX engine
  plus optional AI backdrop plate hook (disabled by default for $0 operation).

Every asset_id is routed to EXACTLY ONE provider — never duplicated.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _deterministic_seed(episode_id: str, scene_id: str, asset_id: str) -> int:
    digest = hashlib.sha256(f"{episode_id}:{scene_id}:{asset_id}".encode("utf-8")).hexdigest()
    return int(digest[:8], 16)


def detect_providers() -> dict[str, dict]:
    blender_bin = shutil.which("blender")
    node_bin = shutil.which("node")
    return {
        "provider_a_3d": {
            "available": (ROOT / "third_party/explainer-video/core/runtime/stage.js").is_file(),
            "engine": "threejs_explainer_runtime",
            "node_available": bool(node_bin),
            "blender_worker_present": (ROOT / "scripts/generate_blender_assets.py").is_file(),
            "blender_bin": blender_bin,
        },
        "provider_b_2d": {
            "available": (ROOT / "third_party/toonflow/assets/engine/props.tsx").is_file(),
            "engine": "toonflow_vector_fx",
            "ai_plate_enabled": os.environ.get("ENABLE_AI_ASSETS", "0") == "1",
        },
    }


def route_episode_assets(episode: dict, out_dir: Path) -> dict:
    """Build a deterministic single-provider asset manifest for an entire episode."""
    out_dir.mkdir(parents=True, exist_ok=True)
    providers = detect_providers()
    episode_id = str(episode.get("episode_id", "ep00"))
    routed: list[dict] = []
    seen_global: dict[tuple[str, str], str] = {}
    counts = {"provider_a_3d": 0, "provider_b_2d": 0}

    for scene in episode.get("scenes", []):
        sid = str(scene.get("id", "scene"))
        for asset in scene.get("assets", []):
            aid = str(asset["asset_id"])
            provider = str(asset["provider"])
            key = (sid, aid)
            if key in seen_global:
                raise ValueError(f"Duplicate asset routing attempt for {sid}/{aid}.")
            if provider not in counts:
                raise ValueError(f"Unknown asset provider '{provider}' for {sid}/{aid}.")
            seen_global[key] = provider
            counts[provider] += 1

            seed = _deterministic_seed(episode_id, sid, aid)
            if provider == "provider_a_3d":
                use_blender = bool(
                    asset.get("prefer_blender_glb")
                    and providers["provider_a_3d"]["blender_bin"]
                    and providers["provider_a_3d"]["blender_worker_present"]
                )
                ext = "glb" if use_blender else "three.json"
                output_path = str(out_dir / "provider_a_3d" / f"{sid}_{aid}.{ext}")
                backend = "blender_glb" if use_blender else "explainer_threejs_procedural"
            else:
                use_ai = bool(asset.get("kind") == "backdrop_plate" and providers["provider_b_2d"]["ai_plate_enabled"])
                ext = "png" if use_ai else "svg.json"
                output_path = str(out_dir / "provider_b_2d" / f"{sid}_{aid}.{ext}")
                backend = "optional_ai_plate" if use_ai else "toonflow_procedural_2d"

            entry = {
                "scene_id": sid,
                "asset_id": aid,
                "kind": asset.get("kind"),
                "provider": provider,
                "backend": backend,
                "seed": seed,
                "position": asset.get("position"),
                "scale": asset.get("scale"),
                "grounded": bool(asset.get("grounded", True)),
                "spec": asset.get("spec", ""),
                "output_path": output_path,
                "validation_status": "planned",
            }
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            if ext.endswith(".json"):
                Path(output_path).write_text(json.dumps(entry, indent=2), encoding="utf-8")
                entry["validation_status"] = "ready_procedural"
            routed.append(entry)

    manifest = {
        "episode_id": episode_id,
        "provider_status": providers,
        "counts": counts,
        "total_assets": len(routed),
        "duplicate_routing_count": 0,
        "assets": routed,
    }
    manifest_path = out_dir / "asset_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-json", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    episode = json.loads(Path(args.episode_json).read_text(encoding="utf-8"))
    manifest = route_episode_assets(episode, Path(args.out_dir))
    print(
        f"Routed {manifest['total_assets']} assets cleanly "
        f"(provider_a_3d={manifest['counts']['provider_a_3d']}, "
        f"provider_b_2d={manifest['counts']['provider_b_2d']}, duplicates=0)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
