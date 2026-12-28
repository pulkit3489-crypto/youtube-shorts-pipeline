# Reference Style Integration

This note records how the two uploaded project archives are being used in the existing Wiggy Kiwi / Kiggy Shorts pipeline.

## What was inside the two archives

### 1. Master Animated Shorts project

The archive contains a reusable animation-production skill, a Remotion/Three.js sample episode, production briefs, acting and facial-expression references, camera and depth-of-field guidance, lighting references, nature/environment helpers, sound-mixing tools, still-review tools, and story templates.

Its most reusable production rules are:
- Pick the story structure that fits the topic (A–E); use Build Chain only when a real causal chain of visible problems and fixes exists.
- Build a specific set with foreground, midground, far background, a readable sky/ceiling, grounded props, material texture and motivated environmental motion.
- Keep explanations inside the world with physical demonstrations and cutaways instead of floating infographic overlays.
- Use motivated camera movement, clear proof shots, coherent colour, practical light, depth of field, character acting and restrained sound design.
- Review stills and audio before treating a render as finished.

### 2. YouTube channel / Reels Studio archive

This archive is a separate HyperFrames project, not the current Remotion upload pipeline. It contains a small Reels Studio project, sample audio and captions, local fonts, HyperFrames setup instructions, and two style sheets:
- `dark-minimal-story`: near-black environment, a focused spotlight, restrained accents, one visual metaphor per scene, close-up/wide-shot contrast, quick visual changes, and a visual loop.
- `cream-grid-hinglish`: warm graph-paper layouts, creator/talking-head cards, Hinglish kinetic typography and lo-fi audio.

The cream-grid style is intended for conversational creator Reels and is not a good default for the animated Kiggy explainer channel. The dark-minimal style is the relevant secondary reference for the fictional Weird Rules track.

## How the references map to this channel

- **Physics track:** Master Animated Shorts production language — detailed stylized environments, physical proof, motivated warm/cool lighting, depth, camera variety, in-world explanations and causal motion.
- **Weird Rules track:** Dark Minimal Story language — darker, more selective lighting, one dominant prop/metaphor, negative space, close/wide contrast, faster visual turns and a visual loop.
- Both tracks retain the existing approved Kiggy model and NPC separation rules.

## Changes made in this branch

1. Added track-specific art-direction guidance to the existing story-generation prompt. The JSON output shape and five-shot contract are unchanged.
2. Corrected environment placement so Weird Rules' fifth shot uses its two-set layout rather than being positioned in the Physics-only workshop location.
3. Added deterministic foreground grass motion, fuller water surfaces/highlights, optional distant traffic and rising steam/smoke when the shot description calls for them. These are local procedural effects, not new AI calls or dependencies.
4. Made generated backdrop plates opt-in. The default render uses the live procedural sky and authored 3D environment instead of hiding the sky behind a flat still plate. Existing plates can still be explicitly enabled with `useBackdropPlates: true`.
5. Added regression tests for track-specific visual direction and environment placement.

## Explicitly unchanged

No workflow schedule, cron expression, trigger, concurrency setting, build slot, publishing delay, upload code, YouTube API call, OAuth secret, voice provider, caption generation, or upload order was changed. In particular, this branch does not edit:
- `.github/workflows/daily-short.yml`
- `.github/workflows/weekly-longform.yml`
- `scripts/run_daily.sh`
- `scripts/youtube_upload.py`
- `scripts/build_edge_tts.py`
- `scripts/make_srt.py`

The Kiggy character appearance, master-reference identity, hair/headwear, face, proportions and outfit are also unchanged.

## Validation still required before production use

Run the Python unit tests, TypeScript type-check, and one low-resolution Remotion render; inspect a contact sheet across all five shots and listen to the final audio. The GitHub Actions workflow must pass before merging. This branch has not changed or enabled the production schedule.
