# Wiki Kiwi — Director-Led Production Architecture

## Mission

Build a new, quality-first YouTube Shorts production system for Wiki Kiwi. The five supplied repositories are the new technical foundation. The previous V2 production logic is explicitly out of scope and must not be imported, called, or silently retained as a fallback.

The goal is not to combine five complete video generators. It is to select compatible components, give each one a single responsibility, and produce a coherent, original, high-retention short with the established Kiwi character identity.

## Editorial direction

Every episode must be planned as a visual story, not narration placed over unrelated pictures.

- Open with a clear visual hook immediately; the first shot must create a question or show a surprising event.
- Escalate the idea through distinct visual beats. Each beat must change the situation, reveal information, or raise stakes.
- Make the narration, visible action, props, environment, and sound describe the same idea.
- Use purposeful shot changes: establishing, medium action, close-up/detail, reaction, and payoff where appropriate. Do not repeat one camera angle for the whole short.
- End with a satisfying reveal, explanation, or visual payoff.
- Use English narration and readable English captions by default.
- Default output is vertical 9:16 for YouTube Shorts. Duration is story-led; avoid padding to hit a fixed runtime.

## Non-negotiable brand constraints

- Preserve the existing Kiwi master identity: yellow spiky hair, green varsity jacket, same face, proportions, and signature colours.
- No leaf on the head.
- Expressions, pose, camera angle, lighting, clothing only when story-required, and environment may change; the character's identity must not drift.
- Kiwi must belong in the scene. Match lighting, scale, perspective, contact shadows, and occlusion.
- Backgrounds must have depth and motivated movement where appropriate: parallax, moving foliage/water/clouds, particles, practical object motion, and camera movement. Do not add motion merely for motion's sake.

## Repository roles and integration policy

### 1. ToonFlow — primary 2D/Remotion composition candidate

Use its MIT-licensed Remotion engine, timeline patterns, vertical safe-zone layout, vector props, sound-effect cues, and voice synchronisation as the first composition candidate. Do not adopt its stick-figure character design as Kiwi. Audit its engine API and examples before copying code.

### 2. CharAI — character-animation experiment

Use the Apache-2.0 engine as an isolated experiment for scripted acting and repeatable character motion. It is not yet approved as the Kiwi rig. First prove that it can preserve the exact master design and export clean layers/frames that can be composited into the chosen scene renderer. Keep its NOTICE and license requirements with any adopted code.

### 3. Explainer Video — 3D scene and cinematic-render experiment

Use its MIT-licensed Three.js/WebGL scene system for environments, physical props, lighting, depth, and camera work only where it produces a clear visual improvement. It is a separate rendering stack, not assumed to be a drop-in Remotion component. Test an export/bridge boundary before adopting it. Do not install its full renderer into every render job by default.

### 4. Stickman Video Director — director and shot-planning reference

Use its workflow concepts for turning a brief into a sequence of visual beats, shot directions, styles, and audio/caption requirements. Do not use its stickman output as the Wiki Kiwi visual identity and do not run a second complete production pipeline beside ToonFlow.

### 5. Free Stick Man Video Skill — motion and QA reference

Evaluate its forward-kinematics rig, asset-manifest discipline, GSAP camera drift, parallax, and contact/pose checks. Reuse only the parts that pass integration tests and licensing review. Avoid duplicating ToonFlow or CharAI character rigs. Camera motion must be deterministic and bounded, not an arbitrary continuous zoom on every shot.

## Rendering decision

Start with one final composition and encoding path. ToonFlow/Remotion is the first candidate because it is already a Remotion-based vertical animation engine. Explainer Video may render self-contained 3D plates or provide a controlled scene layer only after a test proves the bridge. Never run two final renderers for the same scene without a measured quality reason.

## Asset generation

Preserve the two existing asset-generation pathways as separate providers behind one asset interface:

- Provider A: 3D environment/prop assets and scene geometry.
- Provider B: the existing AI/API image or asset-generation provider.

A scene manifest must route each asset to exactly one provider. It must record prompt/specification, visual style, dimensions, seed or reproducibility data when supported, output path, provider, and validation status. Do not generate the same asset twice through both providers. Keep credentials in GitHub Secrets or the existing secure configuration; never write keys into source files or commit history.

## Proposed production stages

1. Topic/brief intake and factual research.
2. Director brief: audience promise, hook, stakes, visual metaphor, payoff.
3. Script and beat sheet generated using the new director workflow only.
4. Shot/asset manifest with character, props, environment, camera, lighting, timing, narration, and sound cues.
5. Asset routing through the two preserved providers.
6. Character acting and environment animation.
7. Voiceover, music, sound effects, and caption alignment.
8. Vertical composition and final render.
9. Automated QA, then targeted retries of failed stages.
10. Final approval gate and existing YouTube publishing integration.

## QA gates

A render is not publishable unless all applicable gates pass:

- Story: hook is immediate; beats escalate; ending pays off the opening.
- Relevance: every important narrated noun/action/number has a matching visual or intentional graphic.
- Character: Kiwi identity and outfit remain consistent; no unwanted head leaf or facial drift.
- Scene: correct objects, materials, scale, perspective, lighting, contact shadows, and depth.
- Motion: no frozen dead sections unless intentional; no detached limbs, foot sliding, clipping, jitter, or camera discontinuity.
- Composition: 9:16 framing; safe caption zones; no important subject hidden by UI overlays.
- Audio: voice is clear; music is ducked under narration; SFX match actions; no clipping or accidental silence.
- Captions: accurate wording, timing, legibility, and safe placement.
- Render: correct dimensions, frame rate, duration, valid video/audio streams, and no black/frozen frames.
- Publishing: upload only after all gates pass; preserve existing channel credentials and publishing safeguards.

Retries must be bounded and stage-specific. Do not regenerate successful assets or rerun the entire episode for a single caption or audio failure.

## Build and test sequence

1. Record pinned source commit SHAs and licenses for all five repositories.
2. Vendor only the required source modules and documentation; do not copy showcase videos, galleries, or large demo media into the production repository.
3. Add license/NOTICE attribution for every copied component.
4. Build minimal adapters and contract tests for each selected integration.
5. Run static/type checks and unit tests.
6. Render one short Kiwi proof scene with a simple environment, one prop, one camera move, voice, SFX, and captions.
7. Inspect contact sheets and audio/video QA output.
8. Run a full episode test only after the proof scene passes.
9. Keep the scheduled publisher disabled until a complete end-to-end render and upload dry-run pass.

## Current verified repository state

The existing target repository was inspected on 2027-01-02. Its main branch currently contains only a scheduler heartbeat workflow, README, and eight reference videos. It does not currently contain an active production renderer or video-generation pipeline. This new architecture is therefore a fresh rebuild, not a small patch to an existing working generator.

The five source repositories are public and readable. The target repository is writable by the connected GitHub account. The source repositories are not writable by this account. Full integration, runtime compatibility, and Kiwi identity preservation remain unproven until the proof-scene tests pass.

## Acceptance criteria

The new pipeline is accepted only when it can repeatedly render a visually coherent, original Wiki Kiwi Short with:
- consistent Kiwi identity;
- script-matched, varied scenes and camera angles;
- visible depth and purposeful motion;
- clean narration, music, SFX, and captions;
- passing automated and visual QA;
- reproducible output;
- and preserved, tested publishing access.

A green unit-test suite alone is not proof of video quality. A rendered proof scene and a reviewed full episode are required.
