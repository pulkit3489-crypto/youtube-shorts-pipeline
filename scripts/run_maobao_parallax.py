#!/usr/bin/env python3
"""Run the vendored Maobao 2.5D renderer for explicitly prepared scene-layer manifests.

The manifest is intentionally explicit: this stage does not invent RGBA layers or
call Antigravity/Nano Banana. It renders layers supplied by the existing asset
pipeline and fails closed on malformed scenes.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RENDERER = ROOT / "third_party" / "maobao_25d" / "scripts" / "render_25d_parallax.py"
CAMERAS = {"figure8_loop", "push_in", "pull_out", "pan_drift", "dolly_zoom", "aerial_roll"}
SCENE_ID = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$")


def load_renderer():
    spec = importlib.util.spec_from_file_location("maobao_renderer", RENDERER)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load vendored Maobao renderer: {RENDERER}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_scene(scene: dict[str, Any], root: Path) -> list[str]:
    errors: list[str] = []
    sid = str(scene.get("scene_id", ""))
    if not SCENE_ID.fullmatch(sid):
        errors.append("scene_id must be a safe 1-64 character identifier")
    narration = str(scene.get("narration", "")).strip()
    if not narration:
        errors.append("narration is required for traceability")
    layers = scene.get("layers")
    if not isinstance(layers, list) or not 3 <= len(layers) <= 6:
        errors.append("layers must contain 3 to 6 entries (background to foreground)")
        return errors
    seen_z: set[float] = set()
    for index, layer in enumerate(layers):
        if not isinstance(layer, dict):
            errors.append(f"layer {index} must be an object")
            continue
        file_name = str(layer.get("file", "")).strip()
        if not file_name:
            errors.append(f"layer {index} is missing file")
            continue
        path = (root / file_name).resolve()
        if root.resolve() not in path.parents:
            errors.append(f"layer {index} file escapes scene directory")
            continue
        if not path.is_file():
            errors.append(f"layer {index} file not found: {file_name}")
        try:
            z = float(layer["z"])
            if not (z > 0):
                errors.append(f"layer {index} z must be positive")
            if z in seen_z:
                errors.append(f"layer {index} duplicates a z depth")
            seen_z.add(z)
        except (KeyError, TypeError, ValueError):
            errors.append(f"layer {index} requires a numeric z depth")
    camera = scene.get("camera") or {}
    preset = str(camera.get("preset", "push_in")).strip().lower().replace("-", "_")
    if preset not in CAMERAS:
        errors.append(f"unsupported camera preset: {preset}")
    return errors


def run_manifest(manifest_path: Path, output_dir: Path, workers: int | None = None) -> dict[str, Any]:
    manifest_path = manifest_path.resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    scenes = manifest.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("manifest.scenes must be a non-empty array")
    renderer = load_renderer()
    output_dir.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, Any]] = []
    failed = False
    for scene in scenes:
        if not isinstance(scene, dict):
            results.append({"scene_id": None, "ok": False, "errors": ["scene must be an object"]})
            failed = True
            continue
        sid = str(scene.get("scene_id", "invalid-scene"))
        scene_root = (manifest_path.parent / str(scene.get("layer_dir", "."))).resolve()
        errors = validate_scene(scene, scene_root)
        if errors:
            results.append({"scene_id": sid, "ok": False, "errors": errors})
            failed = True
            continue
        task_dir = output_dir / sid
        layers_dir = task_dir / "layers"
        layers_dir.mkdir(parents=True, exist_ok=True)
        for layer in scene["layers"]:
            source = (scene_root / str(layer["file"])).resolve()
            shutil.copy2(source, layers_dir / source.name)
            layer["file"] = source.name
        config = {
            "width": int(scene.get("width", 1080)),
            "height": int(scene.get("height", 1920)),
            "fps": int(scene.get("fps", 30)),
            "duration": float(scene.get("duration", 3.0)),
            "focal_length": float(scene.get("focal_length", 1400)),
            "base_zoom": float(scene.get("base_zoom", 1.14)),
            "vignette": float(scene.get("vignette", 0.12)),
            "camera": scene.get("camera") or {"preset": "push_in"},
            "layers": scene["layers"],
            "fx": scene.get("fx") or {"type": "none"},
            "output_name": f"{sid}.mp4",
            "crf": int(scene.get("crf", 20)),
            "preset": str(scene.get("preset", "veryfast")),
        }
        cfg_path = task_dir / "scene_config.json"
        cfg_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
        try:
            verify_cmd = [
                sys.executable,
                str(ROOT / "third_party" / "maobao_25d" / "scripts" / "verify_layers.py"),
                "--task-dir", str(task_dir),
            ]
            verified = subprocess.run(verify_cmd, check=True, capture_output=True, text=True)
            layer_report = json.loads(verified.stdout)
            if not layer_report.get("ok", False):
                raise RuntimeError(f"Maobao layer verification failed: {layer_report.get('verdict', 'FAIL')}")
            renderer.render_from_config(cfg_path, workers=workers, quality="balanced")
            video = task_dir / "output" / f"{sid}.mp4"
            qa = task_dir / "qa" / "qa_video_keyframes.png"
            if not video.is_file() or video.stat().st_size == 0:
                raise RuntimeError("renderer did not produce a non-empty MP4")
            if not qa.is_file() or qa.stat().st_size == 0:
                raise RuntimeError("renderer did not produce its keyframe QA sheet")
            results.append({"scene_id": sid, "ok": True, "video": str(video), "qa_sheet": str(qa)})
        except Exception as exc:
            results.append({"scene_id": sid, "ok": False, "errors": [f"render failed: {type(exc).__name__}: {exc}"]})
            failed = True
    report = {"ok": not failed, "renderer": "vendored-maobao-25d", "scene_count": len(scenes), "results": results}
    (output_dir / "maobao_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--workers", type=int, default=max(1, min((os.cpu_count() or 2) - 1, 4)))
    args = parser.parse_args()
    try:
        report = run_manifest(args.manifest, args.output_dir, args.workers)
    except Exception as exc:
        print(f"MAOBAO ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
