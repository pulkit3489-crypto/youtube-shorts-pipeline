# Upstream Sources, Licenses & Deduplication

All five requested repositories were audited against their exact pinned commit SHAs, licenses, and runtime compatibility. Only the **best non-overlapping source modules** (~1.2 MB total, zero demo-video bloat) were vendored into `third_party/`.

## Deduplication Matrix

| Capability | Winner Kept | Source Repo (License) | Deduplicated / Excluded |
| :--- | :--- | :--- | :--- |
| **Final 9:16 Composition & Timeline** | ToonFlow Remotion safe-zone + sync scripts | `ZALPRO/toonflow` (MIT) | Duplicate HTML/HyperFrames renderers from `free_stick_man_video_skill` & `stickman-video-director` |
| **3D Environments, Camera & Props (Provider A)** | Explainer-Video Three.js runtime + optional `scripts/generate_blender_assets.py` | `doorlessai/explainer-video` (MIT) | 300 MB template showcase media & paid TTS wrappers |
| **2D Vector Props, FX & Plates (Provider B)** | ToonFlow `props.tsx` / `fx.tsx` / `common.tsx` + optional AI plate hook | `ZALPRO/toonflow` (MIT) | Duplicate `stick.tsx` stick-figure rig & 3rd-party demo projects |
| **Character Acting, Gait, Lip-Sync & Checks** | CharAI pure engine (`src/` + `tools/`) driving locked **2.5D `LitCard` Kiggy** | `riponcm/CharAI` (Apache-2.0) | CC BY 4.0 third-party character skins (`skins/`, `media/`, `films/`) |
| **Director Workflow & Beat Planning** | `stickman-video-director` autopilot specs + `pipeline/director_engine.py` | `doorlessai/stickman-video-director` (MIT) | 1.3 GB showcase/audio archive & stickman visual identity |
| **Continuous Drift & Parallax/Contact QA** | Clean-room implementation in `pipeline/director_engine.py` & `validate_scene.py` | `i-amraj/free_stick_man_video_skill` (**NONE**) | Raw source files NOT copied due to missing license |

## Pinned Commits

- **`ZALPRO/toonflow`**: `916ce58b8b2f9a61ef77d1764949b1829d21680e` (MIT — see `third_party/toonflow/LICENSE`)
- **`riponcm/CharAI`**: `da192003129486717d59abc2bbb6d2f214c73da6` (Apache-2.0 — see `third_party/charai/LICENSE` and `third_party/charai/NOTICE`; **no CC BY 4.0 library characters are redistributed**)
- **`doorlessai/explainer-video`**: `ec2b64028ac3716a5dda559dec6551c40c164ba5` (MIT — see `third_party/explainer-video/LICENSE`)
- **`doorlessai/stickman-video-director`**: `a2c66da7f8865c0f1463d2f465c48581a0039683` (MIT — see `third_party/stickman-video-director/LICENSE`)
- **`i-amraj/free_stick_man_video_skill`**: `e8660507960319a8c58495bde2e878cb7b71d5c9` (No license file — referenced conceptually only; zero code copied)

## Attribution Notes

- CharAI engine attribution is preserved in `third_party/charai/NOTICE`. Because Kiggy is an original locked channel character (`brand.json` + `assets/references/kiggy_reference.jpg`), no third-party CC BY 4.0 character skins are used.
- `references/videos/1.mp4`–`8.mp4` remain untouched Git LFS pointers from the user's repository.
