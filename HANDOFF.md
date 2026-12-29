# YouTube Shorts Pipeline — Complete Conversation & Requirements Handoff

**Last updated:** 2026-12-23 (IST)  
**Target:** Portable context package — upload this ZIP (or `HANDOFF_CONVERSATION_AND_REQUIREMENTS.pdf` + `START_HERE_PROMPT.txt`) into **any new chat or new account** so nothing has to be repeated.

---

## 1. User Goals & Locked Decisions (from this conversation)
1. **Channel Goal:** Grow a **YouTube Shorts** channel (`1080×1920`, `30 fps`) with vertical animated explainers in the `master-animated-shorts` style.
2. **Recurring Protagonist (`Pip`):** Same main character in every video, built strictly on the locked `draw.ts` body plan (`setLook('locked')`), with burnt-amber knit beanie (`#E06D22`), twin brass goggles, mustard scarf (`#F0A830`), deep teal explorer jacket (`#1D4E5F`), wide-bean head `#FCF9F4`, warm outline `#160C0E`. Implemented in `episodes/ep01-golf-dimples/src/pipkit.ts` and `brand.json`.
3. **Connected Series Format (*"Looks Stupid. Works."*):** All topics link together through **Pip's Workshop Trophy Shelf** — each episode adds its hero object beside the previous episode's prop and subtly teases the next episode. Queue is in `topics.json` (Ep 01 Golf Ball Dimples → Ep 02 F1 Wooden Skid Plank → Ep 03 Ship Anchor Chain → Ep 04 Round Plane Windows → Ep 05 Skyscraper Pendulum).
4. **Full Daily Automation Pipeline:**
   - Daily trigger (default schedule in `.github/workflows/daily-short.yml`: `30 12 * * *` UTC = **6:00 PM IST**).
   - Auto-pick unused topic → generate script + directed ElevenLabs VO + YouTube metadata + first comment (`scripts/generate_episode.py`).
   - Word timings → burned-in 1-word captions + `.srt` closed captions (`scripts/make_srt.py`).
   - Headless Remotion 4 + Three.js 0.180 render + `ffmpeg ebur128` loudness check (`scripts/check_audio_lufs.py`, target `-14 LUFS`, `<= -1 dBTP`).
   - Automated YouTube Data API v3 upload (`scripts/youtube_upload.py`): `videos.insert` (1,600 units) + `captions.insert` (400 units) + `commentThreads.insert` (50 units) = **2,050 / 10,000 daily quota units**.
5. **Combined Ro-Studio + `master-animated-shorts` Workflow:**
   - Ro-Studio guide (`ro-studio/Ro-Studio-Assistant-Setup-Guide.md`) uses an Android 16 / Xiaomi phone + Google Gemini key + `ServerScriptService`/`StarterPlayerScripts` Luau + 1-Player screen recording + CapCut/VN.
   - Combined setup keeps Remotion/Three.js as the automated headless renderer and generates lightweight companion Luau scripts (`ro-studio/Ep01_GolfDimples_Server.lua`, `Ep01_GolfDimples_Camera.lua`) for optional mobile preview.
6. **Optional Onshape 3D CAD Support (if using Onshape in browser):**
   - Model hero mechanical props (golf ball, F1 skid plank, anchor link, turbine/window frame) in Onshape.
   - Export Part Studio / Assembly as **`.glb` / `.gltf`** (preferred) or **`.obj`**, keep triangle count reasonable for software WebGL, drop into `episodes/<ep>/public/models/<name>.glb`, and load in Three.js (`GLTFLoader` / `useLoader`) inside Remotion.
   - If you meant **using this ZIP on a phone / browser chat** rather than Onshape CAD: just attach `YouTube_Shorts_Pipeline_Handoff.zip` (or the PDF + `START_HERE_PROMPT.txt`) directly to any new chat — no local root directory required!
7. **Project Organization Notes:**
   - Existing Antigravity project created: **`Master Animated Shorts Pipeline`** (user asked to rename to **`YouTube Shorts`** and pin it — chat tools cannot rename or pin projects, so rename/pin in the sidebar).
   - Current state: **Episode 1 rendering is PAUSED** (user asked to stop all other processes and deliver the portable project + PDF ZIP first).

---

## 2. Source Links (Google Drive)
- **Master Animation skill folder (incl. `nature/img/` reference JPGs, 5.44 MB):** https://drive.google.com/drive/folders/13Q6xJM-eQxCoRK9KwrKhVSOgAJkNo1LV
- **Ro-Studio Assistant Setup folder:** https://drive.google.com/drive/folders/13qCNtRZZk2e-a5phUcJwqWfV56UYOlhe
- **Ro-Studio Assistant Setup Guide (Google Doc):** https://docs.google.com/document/d/1JunC37P5nKJnBudDdL5BwKoOxDP1uIm5Px56V7p0898/edit

## 3. Contents of `YouTube_Shorts_Pipeline_Handoff.zip`
- `HANDOFF_CONVERSATION_AND_REQUIREMENTS.pdf` — Formatted printable PDF summary of everything above + setup checklist
- `HANDOFF.md` & `START_HERE_PROMPT.txt` — Copy-paste context for any new chat/account
- `SERIES_BIBLE.md` — Protagonist card (Pip), Ro-Studio vs. Remotion analysis, Ep 01 script
- `YOUTUBE_API_SETUP_GUIDE.md` — Step-by-step OAuth 2.0, quota, caveats, Secrets setup
- `brand.json`, `topics.json`, `requirements.txt`, `.env.example`, `Dockerfile`
- `.github/workflows/daily-short.yml` — Scheduled daily GitHub Actions workflow (6:00 PM IST)
- `scripts/` — `generate_episode.py`, `make_srt.py`, `check_audio_lufs.py`, `youtube_upload.py`, `get_youtube_refresh_token.py`, `run_daily.sh`
- `ro-studio/` — `Ro-Studio-Assistant-Setup-Guide.md`, `Ep01_GolfDimples_Server.lua`, `Ep01_GolfDimples_Camera.lua`
- `master-animated-shorts/` — Complete skill (`SKILL.md`, `references/`, `guides/` PDFs; only 5.44 MB `references/nature/img/` omitted to keep ZIP under 8 MB for chat/project uploads — link above)
- `episodes/ep01-golf-dimples/` — WIP Remotion 4 + Three.js 0.180 starter (`pipkit.ts`, `chars.ts`, `cues.ts`, `words.json`, `draw.ts` hooked; `node_modules` excluded)

## 4. Key Caveats & Security Rules
- **Never hardcode API keys or OAuth tokens** in chat, `brand.json`, or Git. Use `.env` locally, GitHub Secrets for GitHub Actions, or Secret Manager for Google Cloud Run Jobs.
- **Unverified OAuth lock:** YouTube may lock uploads from an unverified Google Cloud OAuth app to **`private`** until API audit verification passes.
- **Pinning comments:** YouTube Data API v3 can *post* a top-level comment (`commentThreads.insert`), but **cannot pin it** (pin manually in YouTube Studio).
- **Fact checks:** Before publishing any episode, verify the exact dates/numbers listed in `topics.json` → `facts_to_verify_before_publish`.
- **Voice commercial license:** Confirm `brand.json` → `voice.commercial_use_confirmed: true` once you pick your ElevenLabs voice.
- **Hosting:**
  - *GitHub Actions (`.github/workflows/daily-short.yml`)* — zero extra cloud setup; CPU-only runner (slower 3D renders).
  - *Google Cloud Run Jobs (`Dockerfile`) + Cloud Scheduler* — scalable, optional L4 GPU; requires a **standard billed GCP project** (not Starter Tier sandbox).
  - *Local / VPS cron* — runs `bash scripts/run_daily.sh`.


## Canonical pipeline (current)
`brand.json` is the source of truth: Wiggy Kiwi (`@wiggykiwi`), host Kiggy, Edge TTS `en-US-AndrewNeural`. Keep `voice.commercial_use_confirmed` false until licensing is confirmed; then change it to true. Canonical skills are `wiggy-kiwi-script-skill/` and `master-animated-shorts/`. Run tests from the repository root: `python3 -m unittest tests/test_growth_pipeline.py -v`.
