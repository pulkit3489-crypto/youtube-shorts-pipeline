#!/usr/bin/env python3
"""Generate story-specific Blender GLB props and transparent previews for Remotion.

The outer process reads the pipeline asset plan. Blender itself runs headlessly
with -b and executes the isolated worker below. No paid API or network calls.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

BLENDER_WORKER = r'''
import argparse
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

def material(name, color, metallic=0.0, roughness=0.42):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

def assign(obj, mat):
    if obj.type == "MESH":
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    return obj

def bevel(obj, amount=0.08):
    mod = obj.modifiers.new("Soft crafted edges", "BEVEL")
    mod.width = amount
    mod.segments = 3
    obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def add_cube(name, loc, scale, mat, edge=0.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign(obj, mat)
    if edge:
        bevel(obj, edge)
    return obj

def add_cylinder(name, loc, radius, depth, mat, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    obj = bpy.context.object
    obj.name = name
    assign(obj, mat)
    bevel(obj, 0.025)
    return obj

def make_prop(label, prompt):
    text = (label + " " + prompt).lower()
    parts = []
    ivory = material("Warm ivory enamel", (0.82, 0.86, 0.78), 0.08, 0.3)
    orange = material("Safety orange", (0.96, 0.25, 0.055), 0.12, 0.34)
    blue = material("Deep engineered blue", (0.045, 0.19, 0.34), 0.58, 0.3)
    steel = material("Brushed pale steel", (0.38, 0.52, 0.59), 0.72, 0.28)
    gold = material("Warm brass", (0.68, 0.39, 0.11), 0.7, 0.25)
    dark = material("Graphite detail", (0.09, 0.13, 0.17), 0.45, 0.34)
    wood = material("Honey wood", (0.48, 0.25, 0.10), 0.0, 0.62)

    if "golf ball" in text or "dimple" in text or "ball" in text:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=0.78)
        ball = bpy.context.object
        ball.name = "Hero dimpled ball"
        assign(ball, ivory)
        for i in range(10):
            lat = -1.12 + i * 0.245
            count = max(5, int(17 * math.cos(lat)))
            for j in range(count):
                lon = (2 * math.pi * j / count) + (i % 2) * 0.16
                x = 0.785 * math.cos(lat) * math.cos(lon)
                y = 0.785 * math.cos(lat) * math.sin(lon)
                z = 0.785 * math.sin(lat)
                bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.032, location=(x, y, z))
                d = bpy.context.object
                d.name = "Inset dimple detail"
                d.scale = (1.0, 1.0, 0.22)
                d.rotation_mode = "QUATERNION"
                d.rotation_quaternion = Vector((x, y, z)).to_track_quat("Z", "Y")
                assign(d, material("Dimple shadow", (0.60, 0.67, 0.64), 0.0, 0.7))
                parts.append(d)
        parts.append(ball)
    elif any(k in text for k in ("car", "crumple", "bumper", "collision", "absorber", "vehicle")):
        parts.append(add_cube("Vehicle front shell", (0, 0, 0.18), (1.9, 0.62, 0.56), blue, 0.13))
        parts.append(add_cube("Energy absorbing orange core", (0, -0.02, -0.28), (1.45, 0.52, 0.34), orange, 0.07))
        for x in (-0.55, -0.18, 0.18, 0.55):
            parts.append(add_cube("Crumple rib", (x, -0.02, -0.55), (0.12, 0.48, 0.34), steel, 0.025))
        parts.append(add_cube("Reinforced cross member", (0, 0.02, -0.78), (1.8, 0.16, 0.13), steel, 0.035))
    elif any(k in text for k in ("wheel", "tire", "rotor", "bearing")):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.58, minor_radius=0.17, major_segments=64, minor_segments=20)
        obj = bpy.context.object
        obj.name = "Precision wheel"
        assign(obj, dark)
        parts.append(obj)
        parts.append(add_cylinder("Metal wheel hub", (0, 0, 0), 0.28, 0.28, steel))
        for i in range(8):
            a = i * math.tau / 8
            parts.append(add_cylinder("Hub bolt", (math.cos(a)*0.20, math.sin(a)*0.20, 0.16), 0.035, 0.045, gold, 16))
    elif any(k in text for k in ("gear", "cog", "tooth", "sprocket")):
        parts.append(add_cylinder("Gear core", (0, 0, 0), 0.58, 0.22, gold, 64))
        for i in range(12):
            a = i * math.tau / 12
            tooth = add_cube("Gear tooth", (math.cos(a)*0.65, math.sin(a)*0.65, 0), (0.22, 0.18, 0.24), gold, 0.025)
            tooth.rotation_euler[2] = a
            parts.append(tooth)
        parts.append(add_cylinder("Gear bore", (0, 0, 0.13), 0.18, 0.08, dark, 48))
    elif any(k in text for k in ("beam", "girder", "frame", "plank", "bar", "rail")):
        mat = wood if any(k in text for k in ("wood", "plank")) else steel
        parts.append(add_cube("Structural beam", (0, 0, 0), (1.85, 0.38, 0.38), mat, 0.09))
        parts.append(add_cube("Reinforcing flange", (0, 0, 0.24), (1.9, 0.12, 0.08), gold if mat == steel else dark, 0.025))
    elif any(k in text for k in ("anchor", "chain", "hook")):
        parts.append(add_cylinder("Anchor shank", (0, 0, 0), 0.10, 1.5, steel))
        for x in (-0.55, 0.55):
            parts.append(add_cube("Anchor fluke", (x, 0, -0.48), (0.78, 0.14, 0.16), steel, 0.06))
        parts.append(add_cylinder("Anchor ring", (0, 0, 0.84), 0.25, 0.10, gold))
    else:
        parts.append(add_cube("Story-specific hero prop", (0, 0, 0), (1.25, 0.48, 0.72), orange, 0.12))
        parts.append(add_cube("Raised detail", (0, 0, 0.42), (0.72, 0.34, 0.12), ivory, 0.04))

    # Keep all generated geometry compact and centred for predictable Remotion placement.
    bpy.context.view_layer.update()
    verts = [obj.matrix_world @ Vector(corner) for obj in parts if obj.type == "MESH" for corner in obj.bound_box]
    if verts:
        # Export a ground-pivoted asset: horizontal centre at the origin and
        # the lowest point exactly on local Y=0. Remotion can then place it on
        # the scene ground without guessing a vertical offset.
        min_x = min(vertex.x for vertex in verts)
        max_x = max(vertex.x for vertex in verts)
        min_y = min(vertex.y for vertex in verts)
        min_z = min(vertex.z for vertex in verts)
        max_z = max(vertex.z for vertex in verts)
        anchor = Vector(((min_x + max_x) * 0.5, min_y, (min_z + max_z) * 0.5))
        for obj in parts:
            obj.location -= anchor
    return parts

def setup_camera_and_lights():
    bpy.ops.object.camera_add(location=(3.2, -4.6, 3.0))
    camera = bpy.context.object
    camera.name = "Asset preview camera"
    camera.rotation_euler = (Vector((0, 0, 0)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 3.4
    bpy.context.scene.camera = camera
    bpy.ops.object.light_add(type="AREA", location=(1.8, -3.0, 4.0))
    key = bpy.context.object
    key.data.energy = 520
    key.data.shape = "DISK"
    key.data.size = 4.0
    key.rotation_euler = (Vector((0, 0, 0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.light_add(type="AREA", location=(-3.0, 1.0, 1.8))
    fill = bpy.context.object
    fill.data.energy = 180
    fill.data.color = (0.35, 0.55, 1.0)
    fill.data.size = 3.0
    fill.rotation_euler = (Vector((0, 0, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True)
    parser.add_argument("--public-dir", required=True)
    args = parser.parse_args(argv)
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    public_dir = Path(args.public_dir)
    public_dir.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except Exception:
        scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 640
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.render.image_settings.color_depth = "8"
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.compression = 20
    scene.render.engine = scene.render.engine
    manifest = {"engine": "blender-headless", "assets": []}

    for shot_index, shot in enumerate(plan.get("shots", []), start=1):
        objects = [a for a in shot.get("assets", []) if a.get("kind") == "object"]
        if not objects:
            objects = [{
                "asset_id": f"shot-{shot_index:02d}-fallback-prop",
                "name": (shot.get("visual") or f"Shot {shot_index} hero object")[:100],
                "prompt": shot.get("visual") or "Distinct story-specific hero prop",
            }]
        for asset_index, asset in enumerate(objects, start=1):
            bpy.ops.object.select_all(action="SELECT")
            bpy.ops.object.delete(use_global=False)
            for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
                for block in list(datablocks):
                    if block.users == 0:
                        datablocks.remove(block)
            parts = make_prop(str(asset.get("name", "Hero prop")), str(asset.get("prompt", "")))
            setup_camera_and_lights()
            stem = f"shot-{shot_index:02d}-prop-{asset_index:02d}"
            image_path = public_dir / f"{stem}.png"
            glb_path = public_dir / f"{stem}.glb"
            scene.render.filepath = str(image_path)
            bpy.ops.render.render(write_still=True)
            bpy.ops.object.select_all(action="DESELECT")
            for obj in parts:
                obj.select_set(True)
            bpy.context.view_layer.objects.active = parts[0]
            bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB", use_selection=True)
            if not image_path.is_file() or image_path.stat().st_size < 1000:
                raise RuntimeError(f"Blender preview missing or empty: {image_path}")
            if not glb_path.is_file() or glb_path.stat().st_size < 1000:
                raise RuntimeError(f"Blender GLB missing or empty: {glb_path}")
            manifest["assets"].append({
                "shot": shot_index,
                "asset_id": asset.get("asset_id", stem),
                "name": asset.get("name", "Hero prop"),
                "src": f"episode-assets/blender/{glb_path.name}",
                "preview": f"episode-assets/blender/{image_path.name}",
                "offsetX": (asset_index - (len(objects) + 1) / 2) * 1.05,
                "scale": 0.9 if len(objects) > 1 else 1.15,
            })
            print(f"BLENDER_ASSET_OK shot={shot_index} id={asset.get('asset_id', stem)} glb={glb_path.name} png={image_path.name}", flush=True)

    Path(args.public_dir).mkdir(parents=True, exist_ok=True)
    manifest_path = Path(args.plan).parent / "blender_assets.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"BLENDER_ASSET_MANIFEST={manifest_path}", flush=True)

if __name__ == "__main__":
    main()
'''

def _expected_asset_count(plan: dict) -> int:
    total = 0
    for shot in plan.get("shots", []):
        objects = [a for a in shot.get("assets", []) if a.get("kind") == "object"]
        total += max(1, len(objects))
    return total


def _qa_asset(path: Path, kind: str) -> dict:
    if not path.is_file() or path.stat().st_size < 1000:
        raise RuntimeError(f"{kind} is missing or suspiciously small: {path}")
    if kind == "GLB":
        raw = path.read_bytes()
        if raw[:4] != b"glTF":
            raise RuntimeError(f"Invalid GLB magic header: {path}")
        version, declared_length = __import__("struct").unpack_from("<II", raw, 4)
        if version != 2 or declared_length != len(raw):
            raise RuntimeError(f"Invalid GLB version/length: {path}")
        chunk_length, chunk_type = __import__("struct").unpack_from("<II", raw, 12)
        if chunk_type != 0x4E4F534A or 20 + chunk_length > len(raw):
            raise RuntimeError(f"GLB JSON chunk is invalid: {path}")
        gltf = json.loads(raw[20:20 + chunk_length].decode("utf-8").rstrip(" \t\r\n\0"))
        meshes = gltf.get("meshes", [])
        nodes = gltf.get("nodes", [])
        if not meshes or not nodes:
            raise RuntimeError(f"GLB has no mesh/node geometry: {path}")
        if not any(mesh.get("primitives") for mesh in meshes):
            raise RuntimeError(f"GLB meshes contain no primitives: {path}")
        return {"kind": kind, "bytes": len(raw), "meshes": len(meshes), "nodes": len(nodes)}
    if kind == "PNG":
        header = path.read_bytes()[:24]
        if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
            raise RuntimeError(f"Invalid PNG header: {path}")
        width, height = __import__("struct").unpack(">II", header[16:24])
        if width < 64 or height < 64:
            raise RuntimeError(f"PNG preview dimensions are too small ({width}x{height}): {path}")
        return {"kind": kind, "bytes": path.stat().st_size, "width": width, "height": height}
    raise ValueError(f"Unknown QA kind: {kind}")


def qa_generated_assets(plan_path: Path, manifest_path: Path, public_dir: Path) -> dict:
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    if not manifest_path.is_file():
        raise RuntimeError("Blender did not produce blender_assets.json.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assets = manifest.get("assets", [])
    expected = _expected_asset_count(plan)
    if expected < 1 or len(assets) != expected:
        raise RuntimeError(f"Asset count mismatch: expected {expected}, got {len(assets)}.")
    checked = []
    for asset in assets:
        for field, kind in (("src", "GLB"), ("preview", "PNG")):
            relative = Path(str(asset.get(field, "")))
            if relative.is_absolute() or ".." in relative.parts:
                raise RuntimeError(f"Unsafe asset path in manifest: {relative}")
            checked.append(_qa_asset(public_dir.parent.parent / relative, kind))
    return {
        "status": "pass",
        "engine": "blender-headless",
        "expected_assets": expected,
        "validated_assets": len(assets),
        "checks": checked,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episode-json", required=True)
    parser.add_argument("--plan", required=True)
    parser.add_argument("--out-dir", required=True, help="Build/current_episode directory")
    parser.add_argument("--public-dir", required=True, help="Remotion public/episode-assets/blender directory")
    parser.add_argument("--blender", default=os.environ.get("BLENDER_BIN", "blender"))
    parser.add_argument("--timeout-seconds", type=int, default=900,
                        help="Total wall-clock budget for all Blender attempts and asset QA (default: 15 minutes).")
    parser.add_argument("--max-attempts", type=int, default=0,
                        help="Maximum attempts; 0 means retry continuously until the total timeout.")
    args = parser.parse_args()

    blender = shutil.which(args.blender) if not Path(args.blender).is_file() else args.blender
    if not blender:
        raise SystemExit("Headless Blender is mandatory but was not found. Install Blender or set BLENDER_BIN.")
    episode = Path(args.episode_json)
    plan = Path(args.plan)
    if not episode.is_file() or not plan.is_file():
        raise SystemExit("episode.json and asset_generation_plan.json must exist before Blender asset generation.")
    if args.timeout_seconds < 60 or args.max_attempts < 0:
        raise SystemExit("--timeout-seconds must be >=60 and --max-attempts must be >=0 (0 = unlimited).")

    import time
    out_dir = Path(args.out_dir)
    public_dir = Path(args.public_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = out_dir / "blender_assets.json"
    qa_report = out_dir / "blender_asset_qa.json"
    worker = out_dir / "_blender_asset_worker.py"
    worker.write_text(BLENDER_WORKER, encoding="utf-8")
    deadline = time.monotonic() + args.timeout_seconds
    errors = []

    attempt = 0
    while time.monotonic() < deadline and (args.max_attempts == 0 or attempt < args.max_attempts):
        attempt += 1
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break

        # Every attempt may use the entire remaining budget. A failed/quick attempt
        # immediately retries; there is no arbitrary attempt-count cap by default.
        attempt_timeout = remaining

        if public_dir.exists():
            shutil.rmtree(public_dir)
        public_dir.mkdir(parents=True, exist_ok=True)
        manifest.unlink(missing_ok=True)
        qa_report.unlink(missing_ok=True)

        command = [
            str(blender), "--background", "--factory-startup",
            "--python", str(worker.resolve()), "--",
            "--plan", str(plan.resolve()),
            "--public-dir", str(public_dir.resolve()),
        ]
        print(
            f"Blender attempt {attempt}; "
            f"attempt_timeout={attempt_timeout:.0f}s; total_budget={args.timeout_seconds}s",
            flush=True,
        )
        try:
            subprocess.run(
                command,
                check=True,
                cwd=Path(__file__).resolve().parents[1],
                timeout=attempt_timeout,
            )
            # Include QA in the same wall-clock budget, not as extra unbounded time.
            if time.monotonic() > deadline:
                raise RuntimeError("Blender generation completed after the total deadline.")
            qa = qa_generated_assets(plan, manifest, public_dir)
            if time.monotonic() > deadline:
                raise RuntimeError("Blender asset QA exceeded the total deadline.")
            qa_report.write_text(json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8")
            print(
                f"BLENDER_ASSET_QA_PASS: {qa['validated_assets']} GLB assets and "
                f"{len(qa['checks']) - qa['validated_assets']} PNG previews validated.",
                flush=True,
            )
            print(f"Headless Blender stage passed on attempt {attempt}.", flush=True)
            return 0
        except subprocess.TimeoutExpired:
            errors.append(f"attempt {attempt}: Blender exceeded the remaining {attempt_timeout:.0f}s budget")
        except (subprocess.CalledProcessError, RuntimeError, ValueError, OSError, json.JSONDecodeError) as exc:
            errors.append(f"attempt {attempt}: {type(exc).__name__}: {exc}")

        print(f"BLENDER_ATTEMPT_FAILED: {errors[-1]}", file=sys.stderr, flush=True)
        remaining = deadline - time.monotonic()
        if remaining > 0 and (args.max_attempts == 0 or attempt < args.max_attempts):
            print(f"Retrying complete Blender generation and QA; {remaining:.0f}s remain in the 15-minute budget.", flush=True)
    qa_report.write_text(json.dumps({
        "status": "fail",
        "attempts": len(errors),
        "timeout_seconds": args.timeout_seconds,
        "errors": errors,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    raise SystemExit(
        "BLENDER_STAGE_FAILED: generation/QA did not pass within the "
        f"{args.timeout_seconds}s total budget. " + " | ".join(errors)
    )


if __name__ == "__main__":
    raise SystemExit(main())
