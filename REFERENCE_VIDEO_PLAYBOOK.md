# Reference Video Playbook (9-Video Reverse-Engineering Standard)

Distilled from `ffprobe` metadata and a 45-frame contact sheet (`Analysis_output_1.png`, 5 evenly spaced frames per video) across 9 vertical 9:16 reference Shorts.

> **Honest scope note:** Camera angles, composition, lighting progression, HUD/signage, caption styling, resolution, FPS, and durations are verified directly from the contact sheet and `ffprobe` output. Exact cut counts, average shot length (ASL), audio stems/BPM, and inter-frame easing curves require running `rea-video decompose <file.mp4> --lang en` on the actual local `.mp4` files.

---

## 1. Verified Specs & Production Families

| Reference Video | Res | FPS | Duration | Visual Family |
|---|---|---:|---:|---|
| Why He Bent A Pipeline Into 1,000 Loops | 480×854 | 30 | 123.8s | 2D card in 3D cel-shaded world |
| He Cut 1,000 Holes in a Brand-New Bridge | 480×854 | 30 | 67.2s | 2D card in 3D cel-shaded world |
| Why Factory Chimneys Wear a Spiral | 720×1280 | 30 | 75.6s | 2D card in 3D cel-shaded world |
| Why Do Planes Get Covered in Green Slime | 720×1280 | 30 | 68.0s | 2D card in 3D cel-shaded world |
| Why Did She Slash Her Own Tires | 480×854 | 30 | 50.6s | 2D card in 3D cel-shaded world |
| Why Some Roads Play Music | 480×854 | 30 | 71.5s | 2D card in 3D cel-shaded world |
| Why He Hung 19 Rusty Chains Across His Own Road | 480×854 | 30 | 69.6s | 2D card in 3D cel-shaded world |
| The Satyr | 360×640 | 30 | 168.2s | Roblox-style 3D blocky *(video-only stream in ffprobe)* |
| Lily Line | 480×854 | 30 | 164.8s | Roblox-style 3D blocky |

### Core Takeaways
- **Explainer sweet spot:** `51–76 s` (mean ~`67 s`, outlier `123.8 s`), `30 fps`, vertical `9:16`.
- **Architecture match:** All 7 engineering explainers use **thick-outlined 2D illustrated character cards inside cel-shaded 3D environments** — the exact stack already implemented in Remotion + Three.js.

---

## 2. Camera Angle Grammar (7 Archetypes)

Assign **one clear narrative job per shot** — avoid random orbiting:

1. **Establishing Wide / Deep Vanishing Point** (*Pipeline f1, Roads f1, Chains f1*): Road, pipe, or bridge leads straight toward the center horizon so scale reads in < 1 s.
2. **Low-Angle Hero / Tower Shot** (*Chimneys f3–4, Bridge f2*): Camera tilted upward from near ground level to make structures feel towering.
3. **Top-Down / Isometric Diagram Cutaway** (*Pipeline f4, Music Road f4*): Clean high-angle isolated prop view to explain invisible physics (expansion loops, grooves, load vectors).
4. **Side-by-Side Split-Screen Comparison** (*Tires f2* — `SMOOTH | CUT`): Instant visual contrast in a single frame with minimal labels.
5. **Cockpit / OTS / Tight Reaction POV** (*Tires f3 & f5, Planes f1/f3/f5, Music Road f3 & f5, Satyr f2 & f4*): Character face occupies `40–60%` of the frame on tension or realization beats.
6. **Motion-Blur Whip-Pan Transition** (*Chains f4*): Fast horizontal pan across a foreground prop (signpost, beam, wall) to motivate scene/time jumps.
7. **Micro / Ground-Level Detail Shot** (*Tires f4 water ripple, Bridge f3 ripple*): Tight low shot proving real-world cause-and-effect.

---

## 3. Lighting & Color Arc (3 Motivated Palettes per Video)

Never keep flat daylight start-to-end:

- **Act 1 — Setup / Weird Choice:** Crisp sky blue + bright sunlit primaries (`day`).
- **Act 2 — Mockery / Escalation / Stress Test:** Warm coral/amber sunset, dusk magenta, or cold overcast blue (`dusk` / `storm` / `cold`).
- **Act 3 — Reveal / Contrast Beat:** Deep night or dark interior with **1 strong practical light / rim light** (`night` / `shop` / `lamp`) — e.g., streetlight + moon, cozy warm table lamp, or glowing mechanism silhouette.

---

## 4. Asset, HUD & World-Building Rules

- **3-layer depth in every wide shot:** Foreground framing (railings, windshield, tires, table) + Midground hero prop + Distant skyline/clouds/mountains.
- **In-world readable props:** Keep signs and vehicle labels legible (`LOW BRIDGE`, truck markings) and use compact top mini-HUD counters when tracking progression (e.g., lap/weather state icons `1 / 2 / 3`).
- **Selective hero detail:** Clean flat/cel colors on backgrounds; concentrate detail strictly on the hero mechanism (grooves, spiral strakes, chains, bridge holes, tire tread cuts).
- **Everyday analogy insert:** Translate abstract engineering/physics into a familiar tabletop or household scene (*Planes f4*).

---

## 5. Caption Safe-Zone Spec

- **Position:** Lower-middle safe zone (roughly `60–75%` down the frame, above YouTube Shorts bottom UI).
- **Chunking:** `1–3` punchy words per beat.
- **Style:** Bold white sans-serif with thick dark outline/drop shadow so text stays legible over bright skies and busy 3D props.

---

## 6. How to Use With Our Pipeline Skills

- **Video reverse engineering:** `skills/rea-video/SKILL.md` (`rea-video decompose <video.mp4> --lang en`)
- **2D-in-3D Remotion + Three.js craft:** `skills/animated-shorts-3d/SKILL.md` + `references/STYLE_BIBLE.md`
- **Motion timing, easing & anticipation:** `skills/motion-design/SKILL.md`
- **Hooks, pacing & retention:** `skills/wiggy-kiwi-script-skill/SKILL.md`, `skills/yt-script/SKILL.md`, `skills/yt-shorts/SKILL.md`, `skills/yt-retention/SKILL.md`, `skills/yt-viral/SKILL.md`
