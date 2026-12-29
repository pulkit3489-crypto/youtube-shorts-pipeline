# Setup Guide: Adding GitHub Actions Secrets

Follow these steps once you're back home to connect live daily uploads and delayed comment replies for `pulkit3489-crypto/youtube-shorts-pipeline`.

> **Security rule:** Paste keys and tokens **only** into GitHub Secrets—never into chat, screenshots, `brand.json`, or Git commits.

## 1. Open GitHub Actions Secrets
Open this direct link:
https://github.com/pulkit3489-crypto/youtube-shorts-pipeline/settings/secrets/actions

*(Or manually: Repo → **Settings** tab → left sidebar **Security → Secrets and variables → Actions**.)*

## 2. Add the 4 Required Secrets
Click **New repository secret** once for each item below:

| Secret Name | Value to Paste | Notes |
| :--- | :--- | :--- |
| `YOUTUBE_CLIENT_ID` | Your `YT` Web application Client ID (`...apps.googleusercontent.com`) | From Google Cloud Console → `My First Project` → Clients → `YT` |
| `YOUTUBE_CLIENT_SECRET` | Your **rotated** Client secret | Create a new secret and disable/delete the old one if it was ever screenshotted |
| `YOUTUBE_REFRESH_TOKEN` | Your **fresh** OAuth refresh token | Generated via OAuth Playground using your own `YT` Web Client ID/secret (tap **Exchange** once) |
| `GEMINI_API_KEY` | Your Google AI Studio Gemini API key | Used for script/metadata generation (`scripts/generate_episode.py`) and delayed comment replies (`scripts/reply_comments.py`) |

## 3. Optional Voice Secrets (When Wiring Audio Step 3)
| Secret Name | Value to Paste | Notes |
| :--- | :--- | :--- |
| `ELEVENLABS_API_KEY` | Your ElevenLabs API key | Only needed if using ElevenLabs instead of free Edge TTS |
| `ELEVENLABS_VOICE_ID` | Your chosen ElevenLabs voice ID | Also confirm commercial license in `brand.json` |

*(Currently `scripts/run_daily.sh` renders with `noAudio:true` until Step 3 TTS + Whisper alignment is wired.)*

## 4. Test & Go Live
1. Confirm all 4 required secret names appear on the Secrets page (GitHub hides their values after saving).
2. Open the **Actions** tab → **Daily YouTube Short Pipeline** → **Run workflow** with `privacy: private` to run your first live end-to-end test.
3. Optional: run **Delayed YouTube Comment Replies** with `dry_run: true` first to verify comment checks.

## Active Schedule & Automation Rules
- **Daily upload workflow (`.github/workflows/daily-short.yml`):** triggers at `03:30 UTC` (**9:00 AM IST**) with a random **5–15 min** `publishAt` jitter (`PUBLISH_JITTER_MIN_MIN=5`, `PUBLISH_JITTER_MAX_MIN=15`).
- **Delayed comments (`.github/workflows/reply-comments.yml`):** runs every 3 hours at `:17`, ignores comments newer than **60 minutes**, and caps at **10 replies/run**. Episode `first_comment` waits **3–10 minutes** (`180–600 s`).
- **AI disclosure:** `containsSyntheticMedia: true` stays enabled by default.
- **Testing-mode caveat:** while your Google Cloud OAuth app remains in **Testing** mode, refresh tokens expire every **7 days** and uploads may stay locked to `private` until app verification passes.
- **Manual step:** YouTube Data API v3 cannot pin comments—pin your top-level comment manually in YouTube Studio if desired.


## Voice configuration
The active pipeline uses Edge TTS configured in `brand.json` as `en-US-AndrewNeural`; no ElevenLabs API key or voice ID is required. Keep `voice.commercial_use_confirmed` false until licensing is confirmed, then change it to true. Run `python3 -m unittest tests/test_growth_pipeline.py -v` from the repository root.
