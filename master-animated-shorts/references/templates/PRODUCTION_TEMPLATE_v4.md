# Production brief: [TITLE] (v4 method)

Copy this file into the new project as `PRODUCTION_BRIEF.md`. Fill in every `[ ]` and table before building, tick items off while building, and ship it with the notes file.
The rules behind each part are in SKILL.md, section 6, in the box "LOCKED PRODUCTION METHOD v4".
A filled-in example is the WW1 observation-tree short in `references/camo-tree/`; its rows are shown in the examples below.

---

## 0. Standing instructions (always on, every short)

| # | Instruction | Done? | Where it shows |
|---|---|---|---|
| 1 | Objects as close as possible to the originals | [ ] | |
| 2 | Inspiration taken from the web (real references) | [ ] | |
| 3 | Built with Python + three.js, time taken (still-review rounds) | [ ] | |
| 4 | Detailed object renders | [ ] | |
| 5 | Sky, trees and relevant objects properly rendered | [ ] | |
| 6 | Additional details in the background | [ ] | |
| 7 | Depth of field, always | [ ] | |
| 8 | Proper textures on every object | [ ] | |

Extra instructions from the user for this short (verbatim):
- [ ]

---



## 0A. Mandatory v2 scene-execution protocol (applies to every generated video)

This is an execution contract, not optional creative guidance. Every generated shot and every visible story-critical asset must be authored against it. The protocol is loaded by the episode generator on every production run. Do not omit a requirement because a shot is short or visually simple.

### A. Asset retention and scene reset
- Before the first shot, explicitly remove unused starter props, default clutter, placeholder boards, and unrelated scenery.
- Declare persistent hero-character and story-prop asset IDs once and reuse the same IDs across cuts. Preserve identity, geometry, materials, scale, and state unless the story explicitly changes or destroys them.
- Do not silently respawn, replace, reset, duplicate, or teleport a retained asset between shots. Any intentional reset, break, hand-off, or replacement must be described as a story event with a visible transition.
- Each shot must list only visible, story-relevant assets and state where each belongs: foreground (FG), midground (MG), or background (BG).

### B. Collisional bounding — mandatory spatial contact
- Use the exact execution term **collisional bounding** in the choreography for every beat that includes a character/object interaction, support, impact, landing, grip, push, pull, pour, or other physical contact.
- Define the contacting asset IDs, contact surfaces/points, expected contact state, and grounded support surface. State whether contact is touching, gripping, supporting, compressing, separating, or colliding.
- Bound the interaction with explicit collision/contact envelopes (shape or region, relative position, and expected overlap/tolerance). Prevent visible gaps, interpenetration, floating, sliding through surfaces, or feet/props hovering above the ground.
- State contact start, maintained-contact interval, and release/separation moment in beat timing. If no contact is intended, explicitly state “no contact”.
- Do not claim a collision has been solved by descriptive wording alone. The finished render must visibly show the declared contact.

### C. Raycast occlusion — dynamic camera visibility
- Use the exact execution term **raycast occlusion** whenever the camera moves, reframes, racks focus, or a foreground object can pass between the lens and a required subject.
- Define the camera-to-target ray (camera origin, target asset ID / focus point), expected occluder asset IDs, and whether each occlusion is intentional or prohibited.
- Re-evaluate visibility over the camera move, not only at the start frame. Keep the active face, hands, contact point, and story-critical prop readable unless an intentional occlusion is specified.
- For intentional occlusion, describe entry, duration, and exit. For prohibited occlusion, change camera path or staging so the required subject is not hidden.
- The finished render must match the declared visibility and focus path. A required subject disappearing behind an unintended object is a failure.

### D. Material state transitions — reactive object physics
- Use the exact execution term **material state transitions** for every reactive material event, including liquid flow/splash, glass fracture, bending, crumpling, tearing, melting, deformation, dust, debris, or particle release.
- For each affected asset ID, define initial state, trigger, intermediate state(s), final state, and the time window/order of each transition.
- Specify visible material properties before and after the event (e.g. liquid volume/shape and wet surface; intact glass to crack network to separated shards; rigid panel to bent/crumpled geometry). Include persistent residue, fragments, or deformation when required.
- State what must remain unchanged on other assets. Do not reset a changed material to its initial state on the next cut unless explicitly repaired or replaced.
- If no reactive event occurs, explicitly state “no material state transition”.

### E. Continuous motion and spatial staging
- Every beat specifies subject asset ID, start/end pose/state, continuous movement, duration/easing, secondary motion, contact physics, and camera synchronisation.
- Anchor FG/MG/BG, screen position, facing, eye-line, ground plane, and camera focus. Keep geography coherent across cuts unless the script explicitly changes location or time.
- Camera movement must be motivated by the narration/action and have explicit start/end framing and focus target. No static placeholder posing in place of an authored action.

### F. Finished-render validation — hard rejection gate
- Validate the finished rendered animation, not only the prompt, JSON, asset plan, or a still description.
- Compare rendered frames across each beat's declared event window against authored contact envelopes, raycast-occlusion visibility, and material state transitions. Check asset persistence and continuity across cuts.
- Reject the scene/video if visible contact breaks, collision gaps or penetration appear, a required subject is unintentionally occluded, a material transition is missing/out of order/reset, an asset changes identity or disappears without a story event, or rendered action contradicts choreography.
- Any physical-state mismatch is a **hard fail**. Do not average it away with a high overall visual score, convert it to a warning, or upload/publish the failed render. Repair and re-render before release.
- A text prompt or successful JSON parse is never evidence that the renderer executed the action. QA must inspect actual rendered output.
- If automated QA can only inspect sampled frames, report that limitation honestly; do not claim continuous collision or motion has been mathematically proven. Reject every visible violation it can detect; unresolved required physical states remain a QA hold.

### G. Existing schema mapping (do not break the episode JSON contract)
Use current episode JSON fields; do not invent a new top-level schema:
- `animation.beats[].physics_and_contact`: collisional bounding, contact IDs/envelopes, grounding, contact timing, material state transitions.
- `animation.beats[].camera_sync` and `camera`: raycast occlusion, camera-to-target, expected occluders, visibility/focus path.
- `asset_specifications.objects[].interaction_mechanics`, `condition_or_motion`, and `animation`: object-specific collision/contact and material-state behavior.
- `asset_specifications.characters[].screen_position` and `rig_and_animation`: persistent identity, grounding, staging, and continuous action.
- `asset_specifications.background.depth_layers_and_details` and `environmental_motion`: FG/MG/BG separation and continuous environmental motion.

The required terms must appear in actual shot choreography, not only a general note. Every beat explicitly covers contact, camera occlusion, and material-state applicability (including an explicit “none” where not applicable).

---

## 1. Basics

- **Topic:** [ ]
- **Story type / length:** [ ]
- **Era, place, season:** [ ]
- **Voice:** [ ]
- **Project folder:** [ ]
- **Output file:** `[Title]_[voice]_v1.mp4`

---

## 2. Hero objects: reference research (instructions 1, 2, 4, 8)

One row per object that is seen close or matters to the story. Fill in the references *before* modelling.

| Object | References looked at (site, item) | Real size | Parts to model | Materials and textures (with bump) | Period details | Changed for the story |
|---|---|---|---|---|---|---|
| [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

*Example row:* field gun | museum photos of a 77 mm field gun | about 1.5 m wheels, 2 m barrel | wheels, axle, bent shield with sighting notch, tapered barrel, recoil cylinder, breech, trail, spade, shells, wicker baskets, scrim net on 4 poles | painted steel (rough 0.6, metal 0.4, bump 1.8), plank wheels, wicker canvas, net with alpha | grey-green paint, wicker shell baskets | none

---

## 3. Sets: sky, trees, background (instructions 5, 6)

Copy `realistic-environments-template.md` (in this folder) into the project as `SETS.md`, and fill in one set sheet per set. List the sets here.

| Set | Shots | Set sheet filled in | Realism effects ticked | Passed the check (part 5) |
|---|---|---|---|---|
| [ ] | [ ] | [ ] | [ ] | [ ] |

---

## 4. Shot list with camera and depth of field (instruction 7)

| # | Words | Camera start → end (position, look, fov) | Focus `fd` | Aperture `ap` | POV? | Inside a small space? | Checked in still |
|---|---|---|---|---|---|---|---|
| 1 | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

Aperture starting values: close dialogue 12-18, mediums 10-12, wides 8-10, long-lens POV about 10 focused on the far subject. A rack focus interpolates `fd`.

### Light plan (SKILL.md, LOCKED LIGHT; values in `references/light-kit/LIGHT.md`)

| Shot | Visible light source | Its colour and place | Set-up (lamp-lit / day / dusk / night) | Rim, and from which side | Polished floor or metal to reflect it | Checked in still |
|---|---|---|---|---|---|---|
| [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

### POV shots (scope, binoculars, keyhole, window)

| Shot | Overlay (reticle or rim) | Subjects to hold, each on its word | Wobble (0.006-0.012 rad × min(1, fov/7)) | Palette lights the subject from the front? | What stares back, rotated to face the lens? |
|---|---|---|---|---|---|
| [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

### Shots inside small spaces

| Shot | Space size | Camera against the far wall? | fov 96-102 | Character scale and riser prop | Light from openings only | Head and shoulders fit? |
|---|---|---|---|---|---|---|
| [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

---

## 5. Still-review log (instruction 3)

Render: `node tools/stills.mjs <round> <frames...>`, then contact-sheet the results with Python and PIL.
Each round, check every shot for:
- a blocked lens;
- a whole face;
- the POV subject inside the hole;
- murk or black areas;
- text the right way round;
- ground showing through.

| Round | Frames | Problems found | Fixes made |
|---|---|---|---|
| a | [ ] | [ ] | [ ] |

Render the final film only after a round with no problems.

---

## 6. Sound (Python)

- [ ] `npx tsx tools/dump_cues.ts` → `voice/cues.json`
- [ ] `python tools/mix.py`: score on the turn words, story effects (synthesised, or from a licensed effects library), a bed per set
- [ ] Voice -14 LUFS, beds about 15 LU under, -14 LUFS integrated, true peak under -1 dBTP
- [ ] Stems and the clean voice kept

---

## 7. Delivery

- [ ] Rendered in the background to a new versioned MP4 (h264, crf 17, AAC 256k, `--gl=angle`)
- [ ] Specs probed, loudness measured (ffmpeg `ebur128`), frames sampled across the film
- [ ] Video shown in chat
- [ ] `[Title]_v[N]_NOTES.md` written: topic check and sources, 3 hooks, 3 titles, script table, honesty note, checklist, plus this brief
