---
name: wiggy-kiwi-script-skill
description: Write high-retention vertical animated YouTube Shorts scripts for Wiggy Kiwi (@wiggykiwi) combining Kiggy's "Looks Stupid. Works." real-engineering universe with short intrigue titles (1-3 words + emoji), strong lighting contrast, 1-word captions, escalating tension, and silence-beat reveals. Use whenever generating episodes, hooks, titles, or voiceover scripts for Wiggy Kiwi.
---

# Wiggy Kiwi High-Retention Script Skill (`Kiggy × Mystery Pacing`)

Original IP only. Apply structural retention patterns (short intrigue titles, recurring-hero framing, dark/bright lighting contrast, escalating clues, silence beats, and single-word captions) — **never copy any other creator's plots, characters, titles, or dialogue**.

## 1. Title Formula (Verified Pattern: 1–3 Words + 1 Emoji)
Keep every title **1–3 punchy words + 1 trailing emoji** with **zero spoiler** (creates an instant curiosity gap):
- Examples for our existing series:
  - Ep 01 (golf dimples): `Dented Ball ⛳` *(alt: `Ruined On Purpose ⛳`)*
  - Ep 02 (F1 skid plank): `Wooden Speed 🪵` *(alt: `Secret Plank 🏎️`)*
  - Ep 03 (anchor chain): `Heavy Truth ⚓`
  - Ep 04 (round plane windows): `Square Trap ✈️`
  - Ep 05 (skyscraper damper): `Sky Pendulum 🏙️`
- Keep a clean, minimal description: 1-line hook + concise hashtags (`#Shorts #Animation #Science #Engineering #WiggyKiwi`).

## 2. Script Structure & Retention Beats
Choose duration by mode:
- **Trial Cut (`12–16 s`, ~40–45 words):** 5 tight shots (`Hook → Ridicule → Proof → Mechanism → Closer + Teaser`).
- **Daily Episode (`50–65 s`, ~175–210 words @ ~205–220 wpm):** `Type A` (Ridiculed Genius) or `Type B` (Inside the System / Rule Mystery).
- **Deep Build (`2:30–2:45`, optional flagship):** `Type E` Build Chain or multi-round mystery escalation.

Mandatory beat rules:
1. **Frame 1 Hook (0–3 s, < 18 words):** Start mid-action with Kiggy + the strange object large in frame. **Never** open with greetings, `"did you know"`, or `"in this video"`.
2. **Mystery / Rule Tension (3–18 s):** Frame the flaw or engineering rule as a dangerous mistake or weird taboo (*"Everyone knew one dent meant ruin."* / *"Break this 10-millimeter wood rule, and you lose everything."*).
3. **Escalation of Three (18–35 s):** Three quick escalating steps, attempts, or clues—cut camera angle every **1.5–2.2 s**.
4. **Silence Beat Before the Turn (0.3–0.6 s pause):** Cut ambient drone briefly right before flipping to the dark violet/cyan reveal or tungsten lamp shot.
5. **Plain-Language Reveal (35–52 s):** Withhold technical jargon until the picture already proved it; name the mechanism once, simply.
6. **Hard-Stop Closer + Shelf Tease (last 4 s, < 12 words):** One quotable closing line, zero verbal CTAs (*no "like/subscribe"* inside the narration). Place the hero prop on Kiggy's Trophy Shelf beside the previous episode's prop and a visual tag teasing the next Short.

## 3. Voice & Caption Rules
- **Narrator:** Free Edge TTS `en-US-AndrewNeural` (`--rate=+18% --pitch=-2Hz`) or commercially licensed ElevenLabs voice.
- **Audio mix:** Crisp voice + subtle dark low drone bed (`-26 dB`), normalized to **`-14 LUFS`** (`<= -1 dBTP`).
- **Captions:** Centered **1-word bold white** text with thick black outline (`Video.tsx`, `top: 1150`) synced via exact `words.json` timings; export `.srt` (4-word chunks) for YouTube `captions.insert`.
- **Visual Contrast & Character Separation:** Alternate crisp daylight sets (`day`) with moody indigo/violet lit benches (`tunnel`) and warm tungsten lamp pools (`shop`), keeping **Kiggy**'s locked signature silhouette (`assets/references/kiggy_reference.jpg`: spiky golden-blonde hair `#F5D245`, green/lime varsity jacket `#1E6B38` / `#92C96B` with kiwi slice patch, blue jeans, black-and-white sneakers) well-lit in every frame. **Every background/NPC character** wears role-appropriate clothes per the script in muted contrasting palettes—never golden spiky hair, green/lime varsity jackets, or kiwi patches.

## 4. Honesty, Monetization & Channel Rules
- Verify factual dates/numbers listed in `topics.json` (`facts_to_verify_before_publish`) before publishing publicly; clearly distinguish dramatized Kiggy scenes from historical facts.
- Always keep `containsSyntheticMedia: true` enabled on upload.
- Publishing cadence: daily `03:30 UTC` (**9:00 AM IST**) + random **5–15 min** `publishAt` jitter (only when `privacy=public`).
- Delayed comments: `first_comment` waits **3–10 min**; viewer comment replies wait **>= 60 min** (max 10/run).
