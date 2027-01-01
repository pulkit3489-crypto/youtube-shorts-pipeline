# Hybrid remote + Blender production architecture

## Decision

Use a two-worker production flow. The remote episode pipeline remains the creative director and final compositor. Headless Blender is an isolated 3D asset worker. They share one immutable per-shot asset plan generated from the V2 episode JSON.

## Remote pipeline owns

- V2 Master Prompt script, story, narration, and per-shot creative brief.
- Shot timing, pacing, character acting/identity instructions, camera blocking and movement.
- Background/set descriptions, environmental motion instructions, and Remotion procedural environment direction.
- Voiceover synthesis, music bed, sound effects, word timing, captions, and subtitle placement.
- Final Remotion composition, character rendering, camera animation, final lighting/grade, technical QC, visual QA, and delivery safeguards.

Character identity and acting stay in the existing Remotion character system. Blender must not regenerate, redesign, recolor, or replace the approved lead character. NPC identity/costume direction also remains in the script and Remotion cast system.

## Blender worker owns

- Story-specific 3D props and geometric objects described in the shot asset plan.
- Mesh construction, bevels/details, object scale/origin, material assignment, and texture-ready surface properties.
- Studio lighting and transparent PNG previews for asset inspection.
- GLB export for use by Remotion, plus a manifest mapping each exported asset to its shot and stable asset ID.
- Structural QA of GLB files and PNG previews.

Blender's preview lighting is for asset inspection. Final scene lighting is authored/applied by Remotion so Blender assets match the scene's time-of-day, environment, shadows, and color grade.

## Execution and synchronization

1. Generate episode.json using the V2 story engine.
2. Generate asset_generation_plan.json from its shot-level asset specifications.
3. Finish the optional Maobao pass first to avoid competing heavy visual workers on the same runner.
4. Start the Blender worker in the background. Its existing 900-second total retry budget and mandatory GLB/PNG QA remain intact.
5. While Blender runs, the remote worker synthesizes voiceover/music, mixes per-shot SFX, creates word timings, and writes captions.
6. Before Remotion starts, wait for Blender to finish. A non-zero exit, missing manifest, or missing QA report blocks rendering; there is no stale-asset fallback.
7. Remotion combines the validated Blender GLBs with the remote script, character animation, camera direction, environments, audio and captions.
8. Existing technical QA, visual release gate, private/public safeguards, YouTube upload behavior, and schedule continue unchanged.

## Resource policy

The heavy Maobao pass runs before Blender starts. Blender overlaps with audio/SFX/caption work, which is a safer first parallelization than running multiple GPU/CPU-heavy renderers simultaneously. The architecture can later add more parallelism only after runner resource measurements show it is safe.

## Safety boundaries

This change does not alter GitHub secrets, credentials, OAuth settings, API scopes, YouTube upload code, publishing approval rules, privacy defaults, comment behavior, or the daily schedule. It changes only the order in which existing asset generation overlaps existing media preparation. A Blender failure is a hard render stop, never a reason to upload an incomplete video.

## Current limitations (honest)

The current Blender generator builds and exports per-shot object props; it does not create the complete environment or character rig. Backgrounds, environmental animation, characters, camera, and final scene lighting remain in Remotion. This split is intentional: it protects the existing 2.5D character identity and avoids trying to make Blender render the entire short.
