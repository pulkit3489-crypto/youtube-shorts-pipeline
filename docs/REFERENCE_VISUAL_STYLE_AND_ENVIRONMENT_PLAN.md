# Reference Visual Style & Environment Upgrade Plan

Date: 2026-12-27
Base: `main`
Working branch: `feature/reference-style-environments`

## Purpose

Translate the five user-uploaded Shorts into a practical visual target for the existing Wiggy Kiwi / Kiggy Remotion pipeline. This is a safe planning update: it does not alter the scheduled workflow, renderer, upload settings, secrets, or character model.

## Reference review

Reviewed sampled frames from these five supplied videos:

- Why Some Roads Play Music
- Why Factory Chimneys Wear a Spiral
- Why He Hung 19 Rusty Chains Across His Own Road
- Why Do Planes Get Covered in Green Slime
- Why Did She Slash Her Own Tires

The sample shows a family of stylized explainer looks rather than one identical rendering technique:

- Roads/music and rusty chains: bright low-poly 3D locations, simple stylized characters, vehicles, signs, roads, houses and landscape depth.
- Factory chimney: outlined/cartoon character design staged inside a stylized industrial 3D location, with large machinery and explanatory inserts.
- Plane de-icing: more fully 3D toy-like characters and vehicles in a detailed snowy airport environment.
- Tire/racing story: game-like racing sets, vehicles, character acting, UI-like information overlays and close-up object shots.

### Shared visual language

1. Vertical 9:16 framing and quick changes in shot scale.
2. Clear, readable silhouettes and bright, high-contrast environments.
3. Story-specific locations and hero objects (roads, factory, airport, race track), not one generic backdrop.
4. Characters participate in the action; they are not merely placed over a background.
5. Frequent explanatory close-ups, cutaways, signs, diagrams and object demonstrations.
6. A stylized, non-photorealistic world. The exact character treatment varies between references, so the pipeline should retain one consistent house style rather than imitate every technique at once.

Note: this review is based on sampled visual frames. It is not a frame-by-frame motion study or a verified transcript/audio mix analysis.

## Current pipeline findings

- The daily workflow is `.github/workflows/daily-short.yml`, scheduled twice daily. It invokes `scripts/run_daily.sh`.
- The current orchestrator generates a story, optional Imagen assets, Edge TTS narration/music, captions, a Remotion render and a YouTube upload. These stages should remain in the same order.
- `scripts/generate_episode.py` already produces 5+ structured story shots with visual/action and camera descriptions, and selects a backdrop from town, track, harbor, airport, city, highway or castle.
- `scripts/generate_scene_assets.py` currently requests two still 9:16 backdrops (hook/reveal) and one hero prop. It does not create a unique animated environment for every shot.
- The shared Remotion episode scene has three fixed stage sets (main stage, stress-test lab, trophy/workshop). It supports dynamic props, ground presets, NPCs, signs and backdrop scenery, but it is not yet a general scene builder driven by each shot's location and action.
- `episodes/ep01-golf-dimples/src/nature.ts` contains reusable procedural sky/cloud, grass, foliage/tree and terrain helpers. Reuse these before adding another rendering engine.
- `episodes/ep01-golf-dimples/src/world.tsx` and `Scene.tsx` already own parts of the world, lighting, fog and camera composition. Extend these rather than introducing a second renderer into the daily path.
- `skills/ugexpart-reels/` is present as a separate manual workflow. Its Cairo/FFmpeg 2D renderer should remain optional; it is not currently the engine used by the daily English Remotion upload path.

## Recommended target for the daily pipeline

Use a consistent stylized 2.5D / low-poly 3D explainer world:

- Keep the established main character model, outfit, proportions and face consistent across episodes.
- Build each shot from a structured scene description: location, time/weather, foreground, midground, background, hero prop, character action, NPC action, camera framing/move, and environmental motion.
- Use procedural motion only where it is visible and relevant: cloud drift, foliage/grass sway, smoke/steam, water/waves, moving vehicles, lights, snow/rain/particles and small prop motion.
- Separate foreground, midground and background for parallax. Use camera pans, tracking, push-ins and close-ups sparingly to support narration.
- Prefer purpose-built reusable scene modules (road/highway, industrial/factory, airport/snow, race track, harbor/coast, town/city) over a single generic backdrop.
- Include explanatory cutaways: cross-sections, arrows, labels, simplified diagrams and hero-object close-ups. Keep labels short and legible on mobile.
- Keep characters integrated into the scene and make them perform the narrated action. Avoid replacing action with a still character pose.

## Character continuity guardrail

The current `brand.json` locks a specific Kiggy design (spiky golden-blonde hair and green/lime varsity jacket). The user's master Wiki Kiwi reference has separately been described as a hair-and-cap design with no leaf on the head or cap. Do not silently overwrite either identity. Before any character-model change, explicitly reconcile the approved master reference with `brand.json` and update all character assets together.

## Low-cost implementation sequence

### Phase A — scene data contract (no extra AI calls)

Extend the existing generated shot JSON with validated, bounded fields for:
- `location`, `time_of_day`, `weather`, `foreground`, `midground`, `background`
- `hero_action`, `character_action`, `npc_action`
- `environment_motion` (wind, clouds, water, smoke, precipitation, traffic)
- `camera_move` and `shot_scale`
- `explanatory_insert` (none, diagram, cross_section, closeup, comparison)

Keep one existing story-generation request. Supply safe defaults for older episode JSON so previous episodes still render.

### Phase B — deterministic local environment modules

Add reusable scene modules to the existing Remotion/Three.js renderer. Seed procedural placement from episode/shot IDs. Reuse cached geometry/materials/textures. Animate with the existing Remotion time/frame input; avoid per-frame network calls or heavy model inference.

### Phase C — shot-aware composition

Connect the generated shot data to a scene resolver. Use the existing camera rig and dynamic props. Add scene-specific sets incrementally, beginning with the most reusable environments (road/highway, factory/industrial, airport/snow, race track). Keep a fallback to the existing stage/lab/workshop scene for unknown or invalid data.

### Phase D — quality and rollout

- Add a local/dry-run JSON validation test and TypeScript type-check.
- Render one short, low-resolution preview from a fixed sample episode.
- Inspect a contact sheet for character consistency, framing, clipping, scene relevance and readable captions.
- Compare render duration and memory against the current baseline.
- Only after preview approval, expose the new scene resolver behind an opt-in environment flag. Do not enable it on the daily schedule by default until it passes.
- Keep the existing scheduled workflow, upload stage, privacy defaults, voice and captions unchanged.

## Explicit non-goals

- No per-frame AI video generation.
- No new paid service, secret or API credential.
- No heavy depth/AI-video model on GitHub Actions.
- No change to the twice-daily schedule or YouTube upload quota behavior.
- No replacement of the Remotion/Three.js renderer with the separate Cairo/FFmpeg skill.
- No character redesign without approval of the master reference.

## Acceptance criteria before production enablement

1. Existing default render remains unchanged when the feature flag is off.
2. A story with multiple locations produces visually distinct, story-relevant sets rather than reusing one static backdrop.
3. Environmental motion is subtle, deterministic and tied to the shot description.
4. Main character identity and outfit remain consistent across shots.
5. Existing captions, audio mix, render validation and YouTube upload still work.
6. Tests and a reviewed preview pass without changing the daily workflow schedule.
