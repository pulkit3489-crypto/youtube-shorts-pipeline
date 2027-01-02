# Reference-led visual engine upgrade

This document records the selected external codebases and the integration contract for Wiki Kiwi. The existing Remotion + Three.js renderer remains the production runtime; do not add a second daily renderer or paid service.

## Selected upstream projects

### Asset creation: SCRIPT3D
- Upstream: https://github.com/llada60/SCRIPT3D
- License: Apache-2.0 (verify licences of its optional Infinigen/model dependencies separately).
- Reuse: its script-backed asset records, semantic Blender operations, scene index, placement constraints and render-feedback loop.
- Integration boundary: adapt the *reproducible asset + metadata* pattern to the existing headless Blender worker. Do not install its full Gradio/agent/Infinigen stack into scheduled CI; that stack is heavy and is not a free hosted inference service.

### Camera, location and prop grammar: Popsikos2DAnimations
- Upstream: https://github.com/olexon515/Popsikos2DAnimations
- License: MIT.
- Reuse: eight cinematic shot archetypes, deterministic camera solving, location registry, reusable prop registry and layered parallax. Its source files are a reference for an adapter, not a drop-in replacement for the current Three.js camera.
- Adaptation: preserve the project's 3D cel-shaded environment and 2D character-card look; translate the shot intent into the existing per-shot Three.js camera rigs.

### Optional prebuilt environment assets: ModKit
- Upstream: https://github.com/JaronKBragg7337/asset-pack-ue-threejs-blender-unity
- License: CC0-1.0.
- Reuse: its modular building pieces and industrial environment props as a small, provenance-tracked asset source. It is not a universal library; only select pieces that fit the narrated location.

## Non-negotiable pipeline contract

1. Every shot must have explicit story-specific background, characters, primary hero object, material, scale, position, lighting and animation specifications.
2. The primary object must be a semantic asset. Unsupported object descriptions must fail asset QA and be regenerated; never silently become an orange cube/black-box placeholder.
3. Camera direction is shot-specific and narration-driven. The seven reference archetypes are establishing wide, low-angle hero, top-down/isometric, split-screen comparison, POV/over-shoulder reaction, motivated whip-pan and ground-level macro.
4. No generic fallback environment, default billboard, decorative board, empty gradient stage or placeholder object may be eligible for render/publish.
5. The asset manifest must preserve stable asset IDs, source repository, licence, generator/script version, dimensions and preview path. Reuse the same asset ID across shots when the physical object is the same.
6. Keep the existing Remotion renderer, audio, captions, schedule and upload flow unchanged during the visual-engine rollout. Gate publishing on visual QA.

## Current implementation scope in this branch

- Remove the Blender worker's generic cube fallback and its fabricated per-shot fallback object. Missing/unsupported hero objects now fail loudly rather than producing a misleading placeholder.
- Strengthen the episode-generation camera prompt and visual QA contract with the reference-video camera grammar.
- Full upstream asset-library ingestion and a shot-engine adapter remain separate follow-up changes; they must be tested with a rendered episode before replacing the current camera/asset runtime.
