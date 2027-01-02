# Wiggy Kiwi — Unified 2.5D + 3D YouTube Shorts Pipeline

This repository combines the existing **twice-daily scheduler** (`09:30 IST` and `19:30 IST`), all **8 retained reference videos** (`references/videos/1.mp4`–`8.mp4`), Kiggy's locked **2.5D `LitCard` master identity** (`brand.json` + `assets/references/kiggy_reference.jpg`), and the **best deduplicated, license-clean modules** from five upstream animation repos (~1.2 MB total, zero media bloat).

## Preserved Schedule (Untouched)
- `.github/workflows/daily-short.yml` keeps the exact triggers:
  - `0 4 * * *` (`09:30 IST`) — `physics` track
  - `0 14 * * *` (`19:30 IST`) — `weird_rules` track
- CI checks run independently in `.github/workflows/pipeline-ci.yml`.

## Integrated Architecture
- **2.5D `LitCard` Character:** Locked Kiggy (spiky yellow hair, dark green varsity jacket with cream sleeves & kiwi logo, **NO leaf on head/cap**) paired with **CharAI** (`Apache-2.0` pure engine in `third_party/charai/`) for acting, gait, poses, and lip-sync.
- **Dynamic 3D Environments (Asset Provider A):** **Explainer-Video** (`MIT` pure Three.js runtime in `third_party/explainer-video/`) + optional grounded Blender `.glb` hero-prop exporter (`scripts/generate_blender_assets.py`).
- **2D Vector/FX & Plates (Asset Provider B):** **ToonFlow** (`MIT` 9:16 Remotion safe-zone layout, vector props, FX, and timeline/voice sync in `third_party/toonflow/`) + optional AI backdrop plate hook (`$0` procedural default).
- **Director & QA:** **Stickman-Video-Director** (`MIT` docs in `third_party/stickman-video-director/`), `pipeline/director_engine.py`, `pipeline/validate_scene.py`, `pipeline/asset_router.py`, and `scripts/visual_release_gate.py`.
- **Clean-Room Rules:** Concepts from `free_stick_man_video_skill` (no license — zero raw source copied) are re-implemented directly inside `pipeline/` for bounded camera drift and parallax/contact safety.

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and [`docs/UPSTREAM_SOURCES.md`](docs/UPSTREAM_SOURCES.md) for the full deduplication matrix, pinned commit SHAs, licenses, and setup instructions.

## Quick Verification
```bash
python3 pipeline/check_compat.py
python3 -m unittest discover -s tests -v
python3 pipeline/run_pipeline.py --track physics --dry-run --out-dir /tmp/proof_physics
python3 pipeline/run_pipeline.py --track weird_rules --dry-run --out-dir /tmp/proof_weird
```
