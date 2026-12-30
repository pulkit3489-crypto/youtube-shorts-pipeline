---
name: wiggy-kiwi-script-skill
description: Write high-retention vertical animated YouTube Shorts scripts for Wiggy Kiwi (@wiggykiwi) combining Kiggy's "Looks Stupid. Works." real-engineering universe with short intrigue titles (1-3 words + emoji), strong lighting contrast, 1-word captions, escalating tension, and silence-beat reveals. Use whenever generating episodes, hooks, titles, or voiceover scripts for Wiggy Kiwi.
---

# Wiggy Kiwi Lead Scriptwriter Skill (`Kiggy × Edu-Fun Master Prompt`)

Original IP only. Transform any engineering, physics, historical invention, biology, or regulatory concept into a standalone vertical animated Short (9:16) that blends high-stakes micro-drama with crystal-clear real-world science. Apply structural retention patterns — **never copy any other creator's plots, characters, titles, or dialogue**.

## 1. Daily Uniqueness, Dual Tracks & 100-Script Scale (Mandatory)
- **Two Separate Tracks, One Shared Hero (`Kiggy`):**
  - **Track 1 — `physics` (`topics.json`):** Real engineering/physics `"Looks Stupid. Works."` episodes (`music_mood`: `curious`). **Mandatory framing:** competition/rivalry backstory + a **concrete prize directly tied to the topic** (e.g., 1-year or 5-year city sewerage/road/port contract, tender, or license — vary every episode!).
  - **Track 2 — `weird_rules` (`weird_rules_topics.json`):** **Completely separate** original fictional stories (`75–120 s` / `1–2 min`, `~260–390 words`) across **all emotional tones** (`comedy`, `emotional`, `bittersweet`, `horror`, `thriller`). **Mandatory opening:** `"In this world..."`, `"In this town..."`, or `"In this city..."` stating the weird rule immediately, followed by **everyday world-building** (how ordinary people/families adapt), **mandatory Mayor lore/incident** (every episode features what happened to *our Mayor* under the rule — varied every time!), **why the rule applies / who enforces it**, and concrete stakes with a fresh Rival (never `Bob`).
  - **Reference-Only Rule (Strict Anti-Repetition):** Any reference story (mirror swaps, rocking chairs, apology counters, etc.) is strictly for pacing, world-building, stakes, and emotional weight — **never** repeat, remake, or copy those plots, props, or casts.
- **Every single run (scheduled or manual Actions run) produces a distinct episode, visual theme, backdrop scenery pack, music mood, and NPC cast** (`GITHUB_RUN_NUMBER` rotation in `generate_episode.py`, alternating `physics` and `weird_rules` when `--track auto`).
- **Storytelling blueprint (varied competition backstory + high-stakes clash):** By default (**most episodes, ~75–85%**), open with a **competition-style backstory** — **never** repeat "two builders" every time! Rotate the rivalry framing every episode across:
  - two **companies** bidding on a contract
  - two **builders / contractors** racing a deadline
  - two **cities / towns** solving the same problem
  - two **governments / agencies / ports / teams** competing for the same record or contract
  - **Never jump straight to the technical point — always build a short human backstory + concrete stakes/prize first!** For competition episodes, give a tangible reward or consequence (e.g., a 1-year or 5-year city contract, exclusive maintenance tender, flagship license, budget approval, championship spot, or public reputation — *treat any example strictly as reference, vary the prize every episode!*).
  - Keep **~15–25%** of episodes non-competition (a ticking deadline/crisis, a stubborn boss ignoring a warning, a mysterious failure investigation, a personal wager, or a quiet emotional story) so the channel never feels formulaic.
  - Use a fresh Authority figure + named Rival (never `Bob`; often include a **T-initial name/team/company** like `Tara`, `Toby`, `Titan Works`, `Tarek`, or `Team T` alongside other rotating names so it stays fresh, never identical) + Kiggy + reacting Crowd → fast textbook build vs "looks stupid" Kiggy build → public mockery quote → time jump / stress test / rule clash → 0.4s silence beat → dead-simple analogy (physics) or sharp twist (weird rules) → payoff + Trophy Shelf closer.
- **Original IP / Copyright safety:** 100% original characters (locked 2.5D Hybrid Kiggy + role-dressed NPCs), procedural Three.js scenery (`town`, `highway`, `harbor`, `airport`, `track`, `city`, `castle`), original scripts, and copyright-free mood-matched procedural audio beds. Never copy Roblox assets, third-party plots, or unlicensed music. Confirm commercial voice licensing before enabling monetization (`brand.json` → `commercial_use_confirmed`).
- Record a `track`, `music_mood`, `uniqueness_fingerprint` (`setting`, `authority`, `rival`, `wager_or_stakes`, `everyday_analogy`/`tone`, `hook_formula`), `npc_cast`, `signs`, and `backdrop` in every generated `episode.json`.

## 2. Title Formula (1–3 Words + 1 Emoji, Zero Spoiler)
Keep every title **1–3 punchy words + 1 trailing emoji** creating an instant curiosity gap:
- Ep 01 (golf dimples): `Dented Ball ⛳`
- Ep 02 (F1 skid plank): `Wooden Speed 🪵`
- Ep 03 (anchor chain): `Heavy Truth ⚓`
- Ep 04 (round plane windows): `Square Trap ✈️`
- Ep 05 (skyscraper damper): `Sky Pendulum 🏙️`
- Keep description minimal: 1-line hook + concise hashtags (`#Shorts #Animation #Science #Engineering #WiggyKiwi`).

## 3. Uniform Protagonist & NPC Separation
- **Protagonist — Kiggy (Locked Across All 100 Episodes):** Stubbornly calm, resourceful, slightly underestimated everyman-inventor/operator. Never change core appearance or outfit (`assets/references/kiggy_reference.jpg`): wide-bean head (`#FCF9F4`), spiky golden-blonde hair (`#F5D245`), forest-green & light-lime varsity jacket (`#1E6B38` / `#92C96B`) with cream striped collar/hem and kiwi-fruit slice left-chest patch, blue denim jeans (`#2D558A`), black-and-white sneakers. Adapt only his immediate prop and environment.
- **NPCs / Rivals:** Every background or rival character wears role-appropriate clothing (apron, coat, suit, overalls, uniform, vest) in muted contrasting colors (`slate`, `taupe`, `burgundy`, `navy`, `ochre`, `grey`, `brown`). **Never** give an NPC spiky golden-blonde hair, a green/lime varsity jacket, or a kiwi patch.

## 4. Physics & Edu-Fun Tone
- Ground every twist in **accurate, verifiable physics, engineering, biology, or compliance mechanics**. Never invent fake science.
- Clearly separate any dramatized fictional framing from the real underlying mechanism in `honesty_note`.
- Explain invisible forces (load vectors, surface tension, thermal expansion, pressure, drag, biology, rules) in plain, concrete visual terms — zero textbook jargon.
- Emotional arc: **laugh at the absurdity first → root for Kiggy second → genuine "aha!" moment third**.

## 5. Script Structure & Retention Beats
Duration modes (calibrated to Edge TTS `en-US-DavisNeural --rate=+20%` ≈ **3.4–3.6 words/sec**):
- **Trial Cut (`12–16 s`, ~40–45 words):** 5 tight shots (`Hook → Ridicule → Proof → Mechanism → Closer + Teaser`).
- **Daily Episode (`55–65 s`, `180–215 words`):** Standard daily Short (active-voice sentences, 6–12 words each, visual beat shift every **2–3.5 s**). *(If TTS rate is lowered to `+0%`, use `145–185 words` for `60–75 s`.)*
- **Multi-Stage Walkthrough (`90–110 s`, ~310–370 words):** Optional flagship only (keep daily renders lean for GitHub Actions free-tier minutes).

Mandatory beat sequence:
1. **In-Media-Res Absurd Hook (`0:00–0:04`, < 18 words):** Start mid-action on a shocking, counterintuitive act, wager, or disaster with Kiggy + the strange object large in frame. **Never** open with greetings, `"Did you know?"`, or abstract definitions.
2. **Escalation & Ridicule (`0:04–0:22`):** Introduce the skeptical boss, mocking crowd, rival, strict inspector, or threat with crystal-clear stakes. Stack quick escalating steps/clues (camera cuts every **1.5–2.2 s**).
3. **Silence Beat Before the Turn (`0.3–0.6 s` pause):** Drop the ambient drone briefly right before flipping to the moody indigo/violet or warm tungsten reveal shot.
4. **Counterintuitive Mechanism Reveal (`0:22–0:45`):** Show why the "crazy" move works using vivid **X-ray, cross-section, or microscopic visual cues** placed inside `shots[]`. Withhold technical jargon until the visual already proved it; name the mechanism once, plainly.
5. **Vindication & Comedic Payoff (`0:45–0:60`):** Earned win for Kiggy + sharp comedic reaction or contrast from the doubters.
6. **Hard-Stop Closer + Shelf Tease (last 4 s, < 12 words):** One punchy, quotable closing line. **Zero verbal CTAs** (*no "like/subscribe/comment"*) inside `narration_plain`. Place the hero prop on Kiggy's Trophy Shelf beside `previous_trophy_prop` with a visual tag teasing `next_episode_teaser`.
7. **Reality Anchor & Comment Hook (`first_comment`):** Ground the real-world takeaway and close with a punchy **binary or personal-choice question** inside `first_comment` (posted 3–10 min after upload) to spark comments without slowing narration retention.

## 6. Pipeline Output Contract (Strict JSON — TTS Safe)
- **Never** mix timestamps or `(visual cues)` into `narration_plain` — `build_edge_tts.py` reads `narration_plain` verbatim!
- Put spoken clean words in `narration_plain` (zero timestamps, zero parenthetical cues, zero `[emotion]` tags).
- Put inline `[emotion]` direction in `narration_directed` (for ElevenLabs v3).
- Put timestamp markers, camera angles, lighting shifts (`day` / `tunnel` / `shop`), X-ray/cross-section visual cues, `kiggy_mood`, and `npc_outfit` inside `shots[]`.

## 7. Scene-by-Scene Asset Specifications (Mandatory)
- Every generated shot must include an `asset_specifications` object covering **every visible background/environment, character, and prop/object** in that shot.
- For backgrounds: describe layout, depth layers, dominant colors, visual style, materials/textures, lighting and distinctive environmental details.
- For characters: identify each character by name/role; specify appearance/proportions, clothing and exact color cues, stylized surface texture, pose/expression and screen position. Keep Kiggy's master-reference identity and outfit locked (no leaf, no cap); keep NPCs distinct.
- For props/objects: specify shape, dimensions/relative scale, colors, material/texture, condition, placement and motion.
- Use consistent descriptions for recurring assets across shots; record only genuine changes in pose, condition, lighting or placement. Avoid vague descriptions and don't omit small but story-relevant elements.
- Keep the visual language cohesive: expressive ink-outlined 2.5D `LitCard` characters (`draw.ts` + `rimcard.tsx` + `lightkit.tsx`) inside richly textured procedural 3D environments guided by `master-animated-shorts/references/nature/img/`, `LIGHT.md`, `ACTING.md`, `LOOK_MOTION.md`, and Google `three-live` parametric domain kits (`third_party/google-three-live/three-live/src/kit-*.ts`). Never blocky cube avatars or photorealistic humans. These specifications are render guidance, not spoken narration.
- JSON shape per shot: `asset_specifications: { background: {...}, characters: [...], objects: [...] }`.

## 8. Voice, Captions & Channel Rules
- **Narrator:** Free Edge TTS `en-US-DavisNeural` (`--rate=+20% --pitch=+0Hz`) or commercially licensed ElevenLabs voice.
- **Audio mix:** Crisp voice + subtle dark low drone bed (`-26 dB`), normalized to **`-14 LUFS`** (`<= -1 dBTP`).
- **Captions:** Centered **1-word bold white** text with thick black outline (`Video.tsx`, `top: 1150`) synced via `words.json`; export `.srt` (4-word chunks) for YouTube `captions.insert`.
- Verify `facts_to_verify_before_publish` before public release and keep `containsSyntheticMedia: true` enabled on upload.
- Publishing cadence: daily `03:30 UTC` (**9:00 AM IST**) + random **5–15 min** `publishAt` jitter (only when `privacy=public`).
- Delayed comments: `first_comment` waits **3–10 min**; viewer comment replies wait **>= 60 min** (max 10/run).

## 9. Reference-Video Camera, Lighting & Companion Skills
Follow `REFERENCE_VIDEO_PLAYBOOK.md` when populating `shots[]`:
- **Camera angle archetypes (1 clear job per shot):** `establishing_wide` (deep vanishing point), `low_angle_hero` (scale), `top_down_diagram` (cutaway/isolated physics), `split_comparison` (`A | B` instant contrast), `cockpit_ots_pov` (face 40–60% on tension/shock), `whip_pan_blur` (scene jump), `micro_detail` (cause-and-effect close-up).
- **3-act lighting arc (never flat daylight start-to-end):** Act 1 crisp `day` → Act 2 warm `dusk` / `storm` / cold overcast → Act 3 dark `night` / `shop` with **1 strong practical or rim light** for the reveal.
- **In-world clarity:** Prefer readable signage, compact top progression mini-HUDs when helpful (e.g. step/weather/lap icons), 3-layer depth, and one everyday analogy insert for abstract mechanisms.
- **Caption safe zone:** `1–3` short bold white words with dark outline in the lower-middle safe zone (above Shorts bottom UI).
- **Companion free MIT skills in `skills/`:**
  - `skills/rea-video/` — Shot-by-shot video reverse engineering (`VIDEO.md` + `report.html`)
  - `skills/animated-shorts-3d/` — 2D-in-3D Remotion + Three.js style bible
  - `skills/motion-design/` — Easing, timing, anticipation, and overshoot principles
  - `skills/yt-script/`, `skills/yt-shorts/`, `skills/yt-retention/`, `skills/yt-viral/` — 21 hook formulas, hook scoring, Shorts pacing, and retention diagnostics
