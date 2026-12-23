# Master Animated Shorts — Series Bible & Pipeline Comparison

## 1. Series Concept: *Looks Stupid. Works.*
- **Format:** Vertical YouTube Shorts (`1080×1920`, `30 fps`, 40–65 s full episodes; 12–16 s trial reels).
- **Hook Rule:** Frame 1 shows the strange physical act already in motion. One sentence, under 20 words, finished within 2–6 s. No greeting, no intro, no "did you know".
- **Connected World Continuity:** Every episode takes place in the same recurring universe hosted by **Pip**. At the end of each episode, Pip places the episode's hero object on his warm lamp-lit **Workshop Trophy Shelf** — right beside the previous episode's prop — and plants a small visual teaser for the *next* episode.

## 2. Recurring Protagonist Card (`brand.json` → `host`)
| Field | Value |
|---|---|
| **Name** | **Pip** |
| **Role** | Curious tester / accidental test dummy who mocks "stupid-looking" engineering until physics proves him wrong |
| **Head Shape** | `wide bean`, tilted `3°`, flat off-white `#FCF9F4`, soft lilac shade away from strongest light |
| **Hero Marker (never changes)** | **Burnt-amber knit beanie (`#E06D22`) with twin brass inventor goggles (`#D9A438` / `#6CCCE6` lenses)** + **mustard-amber scarf (`#F0A830`)** |
| **Costume** | Deep teal explorer jacket (`#1D4E5F`), dark trousers (`#232B34`), leather crossbody strap with brass buckle, bellows pockets with ochre stitching, tiny red pencil, utility belt |
| **Line Style** | Locked `#160C0E` near-black warm brown, bottom-heavy outline, painted at 2× resolution |
| **Default Expression** | `smug` (tapered brow, flat-topped half-oval eye, slight off-center leaf smirk) |
| **Signature Expression** | `shock` (ring eyes with tiny dots + tiny `o` mouth when the hidden mechanism clicks) |

## 3. Connected Pipeline Analysis: Ro-Studio vs. `master-animated-shorts`

| Dimension | Ro-Studio Pipeline (from Drive guide) | `master-animated-shorts` Pipeline (from PDFs/skill) | Combined Unified Pipeline |
|---|---|---|---|
| **Where it runs** | Android phone (Xiaomi / Android 16) using Google Gemini key | Desktop / Cloud / GitHub Actions (Node 22, Python 3.12, ffmpeg) | **Headless Remotion** renders daily master MP4; **Ro-Studio** acts as optional mobile sandbox/preview |
| **Scene & Camera** | `ServerScriptService` Luau builder + `StarterPlayerScripts` camera `LocalScript` | Remotion 4 + Three.js 0.180 + `cues.ts` (monotone Hermite keys, DOF) | Each episode generates **both** Remotion code **and** lightweight companion Luau scripts |
| **Characters** | Generic Roblox rigs | Locked 2D-on-3D flat-paint cards (`draw.ts`, `pipkit.ts`, `lookmotion.ts`) | **Pip** locked via `pipkit.ts` for consistent channel identity |
| **Lighting & Physics** | Roblox lighting; crashes on heavy Toolbox meshes on Android 16 | `lightkit.tsx` (violet shadows, colored bloom, rim glow), `audit.mjs`, `cam_check.ts` | Keep Ro-Studio scenes lightweight (1 Player mode); run full lighting/audit gates in Remotion |
| **Voice & Captions** | ElevenLabs audio manually combined in CapCut / VN | `gen_take.mjs` + `transcribe.py` + `words.json` burned-in 1-word captions + `mix.py` (-14 LUFS) | Automated TTS + Whisper timings → burned-in 1-word captions + exported `.srt` for YouTube |
| **Publishing** | Manual export & upload | Local MP4 output (`out/short.mp4`) | **YouTube Data API v3**: `videos.insert` + `captions.insert` + `commentThreads.insert` |

## 4. Episode 1 Trial Script: *The Dented Golf Ball* (~14 s trial cut)
| Shot | Time (approx.) | Line | Action & Visible Light |
|---|---|---|---|
| **S1 — Hook** | 0.0–2.6 s | "He smashed twenty dents into a brand-new golf ball." | Low fairway tee box push-in; Pip winds up and hits ball on *smashed* (mid-morning side-lit sun, real shadows). |
| **S2 — Ridicule** | 2.6–4.7 s | "Everyone laughed. Why ruin a smooth ball?" | Over-the-shoulder medium; `"SMOOTH = FAST?"` chalkboard sign behind Pip; smug → puzzled brow. |
| **S3 — Proof** | 4.7–8.3 s | "You see, smooth balls drag a giant pocket of slow air behind them." | Cool violet wind-tunnel bench; cyan intake ring glows; smooth ball trails huge red/magenta turbulent wake. |
| **S4 — Mechanism** | 8.3–10.4 s | "Dents trap air close, shrinking the drag." | Dimpled ball swaps in; bright cyan/gold laminar ribbons hug tight; Pip leans in with `shock` expression. |
| **S5 — Closer + Ep 02 Tease** | 10.4–12.7 s | "Ugly ball. Way longer flight." | Warm tungsten workshop lamp; Pip puts dented golf ball on trophy shelf beside wooden F1 plank labeled `NEXT`. |

*(Note: Expand to ~45–60 s for full production YouTube Shorts using the 12-beat Type A table in `master-animated-shorts/SKILL.md`.)*
