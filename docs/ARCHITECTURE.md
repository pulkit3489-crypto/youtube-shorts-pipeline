# Wiggy Kiwi Unified 2.5D + 3D Automated Pipeline Architecture

This architecture integrates the best deduplicated components from the five evaluated repositories into a **single compatible, error-free automated workflow** aligned with the existing **twice-daily schedule** (`09:30 IST` / `04:00 UTC` Physics, `19:30 IST` / `14:00 UTC` Weird Rules).

> `.github/workflows/daily-short.yml` retains its exact `0 4 * * *` and `0 14 * * *` cron triggers untouched. Automated CI verification runs separately in `.github/workflows/pipeline-ci.yml`.

## Pipeline Flow

```mermaid
flowchart TD
    S["Scheduler (09:30 IST Physics / 19:30 IST Weird Rules)"] --> D["1. Director Engine (pipeline/director_engine.py)"]
    D -->|"9:16 scene contract JSON"| V["2. Strict Validator (pipeline/validate_scene.py)"]
    V -->|"valid shots + locked Kiggy"| R["3. Dual Asset Router (pipeline/asset_router.py)"]
    R -->|"3D worlds, hero props, GLB"| PA["Provider A: Explainer-Video Three.js + optional Blender (.glb)"]
    R -->|"2D FX, vector overlays, plates"| PB["Provider B: ToonFlow Vector/FX + optional AI plate"]
    D -->|"narration_plain + directed 0.4s beat"| AU["4. Audio & Sync (Edge TTS -14 LUFS + SRT + CharAI speech/gait)"]
    PA --> C["5. Unified 9:16 Composer (ToonFlow Remotion + 2.5D LitCard Kiggy)"]
    PB --> C
    AU --> C
    C --> QA["6. QA & Release Gate (check_compat + video/audio + visual_release_gate)"]
```

## Non-Negotiable Visual Locks

- **Main Character (`Kiggy`):** 2.5D `LitCard` (thick ink-outlined illustrated character with smooth wrap lighting, rim crescent, and ground contact shadow) matching `assets/references/kiggy_reference.jpg` and `brand.json`:
  - Spiky golden-blonde hair
  - Dark green varsity jacket with cream sleeves and kiwi logo
  - Dark trousers and green/white sneakers
  - **NO leaf on the head or cap**
- **NPC Contrast:** Contrasting muted palettes and role-appropriate attire (`suit`, `apron`, `overalls`, `uniform`, etc.); never matching Kiggy's hair, varsity jacket, or kiwi patch.
- **3D Environments:** Dynamic layered Three.js diorama worlds with distinct foreground, midground, and background parallax layers, grounded floors (`y = 0`), motivated lighting, and zero blank/flat placeholder voids.
- **Dynamic Camera & Arranger:** Adjacent shots must rotate framing/angle (`wide_establishing`, `medium_action`, `low_angle_hero`, `macro_closeup`, `overhead_reveal`, `reverse_reaction`, `push_in_payoff`), use bounded deterministic drift, and keep props separated from Kiggy's silhouette and caption safe zones (`bottom >= 420px` clear on `1080×1920`).

## Both Asset Pipelines Retained (Zero Duplicate Generation)

Every scene asset is routed by `pipeline/asset_router.py` to **exactly one** provider:

1. **Provider A (`provider_a_3d`):**
   - Primary: `third_party/explainer-video/core/runtime/` (`stage.js`, `physical-world.js`, `primitives.js`, `cinema.js`, `motion.js`, `shaders.js`, `glb-loader.js`)
   - Optional worker: `scripts/generate_blender_assets.py` (exports grounded `.glb` props when Blender is installed; skipped gracefully otherwise)
2. **Provider B (`provider_b_2d`):**
   - Primary: `third_party/toonflow/assets/engine/` (`common.tsx`, `fx.tsx`, `props.tsx`, `fomo-props.tsx`)
   - Optional worker: AI backdrop plate hook (only when explicitly enabled and keyed; `$0` procedural default)

## Single-Command Local Execution & Verification

```bash
# 1. Verify full cross-repo compatibility (Python, JS/MJS, JSON, Kiggy lock, schedule)
python3 pipeline/check_compat.py

# 2. Run end-to-end dry-run (Director -> Validator -> Dual Asset Router -> Sync -> Bundle)
python3 pipeline/run_pipeline.py --track physics --dry-run --out-dir build/proof_physics
python3 pipeline/run_pipeline.py --track weird_rules --dry-run --out-dir build/proof_weird

# 3. Run unit tests
python3 -m unittest discover -s tests -v
```

## Optional Runtime Dependencies

| Tool | Required For | Status |
| :--- | :--- | :--- |
| `python3` (3.12+) | Director, validator, asset router, audio/QC scripts | Preinstalled |
| `node` (22+) | Syntax checks, CharAI checks, Explainer-Video runtime, Remotion | Preinstalled |
| `ffmpeg` / `ffprobe` | Audio mastering (`-14 LUFS`), MP4 mux/QC, contact sheets | Preinstalled / CI install |
| `edge-tts` (`pip install edge-tts`) | Free neural voiceover + word timestamps | Optional live mode |
| `remotion` + `three` (`npm install`) | Final `1080×1920 @ 30fps` MP4 render | Optional render worker |
| `blender` | Optional high-detail `.glb` hero prop exports (Provider A) | Optional worker |

## Safety & Cost Rules

- `$0` default stack: procedural 3D/2D + free Edge TTS + local checks.
- No secrets stored in code or git history.
- Keep `daily-short.yml` schedule untouched (`09:30 IST` and `19:30 IST`).
- Automated visual QA (`scripts/visual_release_gate.py`) evaluates the approved 2.5D `LitCard` style and blocks blank/ungrounded/inconsistent renders.
