# Master Animated Shorts — Series Bible & Pipeline Comparison

## 1. Series Concept: *Looks Stupid. Works.*
- **Format:** Vertical YouTube Shorts (`1080×1920`, `30 fps`, 40–65 s full episodes; 12–16 s trial reels).
- **Hook Rule:** Frame 1 shows the strange physical act already in motion. One sentence, under 20 words, finished within 2–6 s. No greeting, no intro, no "did you know".
- **Connected World Continuity:** Every episode takes place in the same recurring universe hosted by **Kiggy**. The story location changes to fit the episode, while Kiggy's personality and visual identity remain consistent. When it suits the ending, Kiggy returns the hero object to the warm lamp-lit **Workshop Trophy Shelf**, where previous episode props create visual continuity and a subtle teaser can hint at the next story.

## 2. Recurring Protagonist Card (`brand.json` → `host`)
| Field | Value |
|---|---|
| **Name** | **Kiggy** |
| **Role** | Curious, kind-hearted and inventive recurring hero who investigates unusual rules and counterintuitive real-world physics |
| **Head Shape** | Preserve the approved master character image's exact head, face, hair and headwear proportions |
| **Hero Marker (never changes)** | Approved master image: dark green varsity jacket with cream sleeves, white kiwi-logo T-shirt, dark trousers and green/white shoes; preserve the exact master hair/headwear, with no leaf |
| **Costume** | Preserve the approved master outfit; do not invent new accessories or alter colours between shots |
| **Line Style** | Locked `#160C0E` near-black warm brown, bottom-heavy outline, painted at 2× resolution |
| **Default Expression** | Curious, friendly and expressive; preserve the master face design |
| **Signature Expression** | Readable surprise/realisation through the same master face, without changing facial identity |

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


## Canonical configuration
`brand.json` is the single source of truth: channel **Wiggy Kiwi** (`@wiggykiwi`), host **Kiggy**, Edge TTS **en-US-AndrewNeural**. Keep `voice.commercial_use_confirmed` false until voice licensing is confirmed, then change it to true. Canonical skills: `wiggy-kiwi-script-skill/` + `master-animated-shorts/`.
