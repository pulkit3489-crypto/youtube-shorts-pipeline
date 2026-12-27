# Animated Environment Integration Audit

Date: 2026-12-27
Target: `youtube-shorts-pipeline`
Branch: `feature/animated-environment-audit`

## Goal

Make each generated story feel like a living 2D/2.5D animated world (not a still image behind a character), while preserving the existing daily schedule, voice, captions, render, and YouTube upload path. Prefer deterministic local rendering over per-frame or per-scene hosted AI calls.

## What the repository already has

- `scripts/generate_episode.py` selects a story backdrop from: town, track, harbor, airport, city, highway, castle.
- `scripts/generate_scene_assets.py` currently asks Imagen for two 9:16 backdrops (hook/reveal) and one hero prop. This is not a per-shot animated environment generator.
- `scripts/run_daily.sh` renders with Remotion and `@remotion/three`; the existing render is already a Three.js scene, not a simple FFmpeg slideshow.
- `episodes/ep01-golf-dimples/src/nature.ts` is already a substantial local procedural nature kit: sky shader/cloud field, instanced grass geometry, foliage/tree materials and related procedural textures. Reuse this before adding another engine.
- `episodes/ep01-golf-dimples/src/world.tsx` already moves the cloud field over time and selects world/ground presets from the episode props.
- `episodes/ep01-golf-dimples/src/Scene.tsx` owns the lighting, fog, camera and world composition.

## External open-source projects reviewed

These are references/candidate components, not dependencies to install wholesale:

1. **reeleehq/burns** — https://github.com/reeleehq/burns  
   Small Ken Burns pan/zoom helper for stills. Useful only as an optional fallback for image-only shots. It does not create wind, waves, moving leaves, or independent depth layers. Avoid adding it if the existing Remotion camera rig already covers the needed move.

2. **inematds PixFlow** — https://inematds.github.io/pixflow/en/  
   Describes deterministic 2.5D parallax, depth maps, camera moves, grading and Remotion/FFmpeg output. Worth studying for compositing ideas, but do not copy/install until its repository license, runtime dependencies, and compatibility with the current pinned Remotion version are verified.

3. **rampall/depthflow** — https://github.com/rampall/depthflow  
   Image-to-parallax video renderer optimized for powerful GPUs (the project describes RTX 3060-class performance). Not a good default for this low-resource/cloud quota-sensitive pipeline.

4. **mrityunjay/img2vid** — https://github.com/mrityunjay/img2vid  
   Offers flat, depth-parallax and AI video modes, but its README describes large local model requirements (including roughly 24 GB for its AI motion mode). Do not put this on the daily GitHub Actions path.

5. **xyzzyapps/doge-world** — https://github.com/xyzzyapps/doge-world  
   Demonstrates procedural Three.js meadow wind, animated grass, clouds and waterwheel. Useful as a visual/shader reference; not a drop-in video pipeline dependency.

## Recommended implementation (low-quota path)

1. Keep one story-generation call. Extend its structured shot data with a compact environment spec: location, time/weather, foreground/midground/background layers, wind strength/direction, water type, cloud drift, camera move, and mood.
2. Build a deterministic local environment library from the existing `nature.ts` and `world.tsx` helpers. Add only reusable motion primitives:
   - grass/flower sway using a low-frequency wind function;
   - tree branch/canopy sway with small phase offsets;
   - ocean/water shader or layered wave planes with slow directional motion;
   - cloud drift and atmospheric particles;
   - depth-separated layers and camera parallax.
3. Seed procedural placement from episode/scene IDs so reruns produce the same layout and do not need new image API calls.
4. Generate or reuse only a small number of static hero/environment textures per episode when the procedural scene cannot cover the setting. Cache by prompt/style/asset key.
5. Keep the existing Remotion render and YouTube upload stages unchanged. Add an opt-in feature flag and a low-resolution preview/QC render before enabling it in the scheduled job.
6. Avoid per-frame AI video generation and heavyweight depth models in GitHub Actions. Those are likely to increase runtime, memory use, failures, or quota consumption.

## Safety and rollout

- This audit branch is isolated from `main`; no production workflow or schedule has been changed.
- No external repository has been copied into the project and no new dependency/API call has been added.
- Before production enablement, verify licenses for any code actually reused, test the Remotion render, compare runtime and output size, and confirm the scheduled workflow still passes.
