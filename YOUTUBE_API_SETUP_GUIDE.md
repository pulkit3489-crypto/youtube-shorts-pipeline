# YouTube Data API v3 Automated Upload — Setup Guide

## Quota Cost Per Daily Short
| Step | API Endpoint | Units |
|---|---|---:|
| Upload vertical MP4 | `videos.insert` | 1,600 |
| Upload `.srt` closed captions | `captions.insert` | 400 |
| Post top-level comment | `commentThreads.insert` | 50 |
| **Per-Short total** | | **2,050 / 10,000** |

The scheduled routine builds up to three Shorts per day (**6,150 units/day** for uploads, captions, and first comments), before optional delayed comment replies.

*(Tip: Pinning a comment is NOT supported by the YouTube Data API v3 — pin in YouTube Studio manually if desired.)*

## One-Time OAuth 2.0 Setup (Desktop/Laptop Browser)
1. Open **Google Cloud Console** → create or select a standard GCP project (not Starter Tier sandbox).
2. Enable **YouTube Data API v3**.
3. Configure **OAuth consent screen** (External → add your YouTube Google account as a Test User while unverified).
4. Add scopes:
   - `https://www.googleapis.com/auth/youtube.upload`
   - `https://www.googleapis.com/auth/youtube.force-ssl` (required for `commentThreads.insert`)
5. Create **OAuth Client ID → Desktop app**, download JSON as `client_secret.json`.
6. Run locally once:
   ```bash
   pip install google-auth-oauthlib
   python3 scripts/get_youtube_refresh_token.py --client-secret client_secret.json
   ```
7. Store the printed `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, and `YOUTUBE_REFRESH_TOKEN` in **GitHub Repository Secrets** (for `.github/workflows/daily-short.yml`) or **GCP Secret Manager** (for Cloud Run Jobs). Never commit `client_secret.json` or `.env`.

## Required Secrets / Env Vars
- `GEMINI_API_KEY` — script & metadata generation (`scripts/generate_episode.py`)
- `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID` — commercial voiceover generation (`master-animated-shorts/references/camo-tree/tools/gen_take.mjs`)
- `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN` — automated upload/captions/comments
- `YT_PRIVACY` — `private` (safe default), `unlisted`, or `public`

## Important Caveats
- **Unverified OAuth app restriction:** Uploads from an unverified API project may be locked to `private` until you pass Google's YouTube API Services compliance audit.
- **Shorts classification:** Vertical (`9:16`, `1080×1920`) videos up to 3 minutes are automatically treated as YouTube Shorts; include `#Shorts` in description/title as standard practice.
- **Synthetic content / Kids flags:** `scripts/youtube_upload.py` sets `selfDeclaredMadeForKids: false` and `containsSyntheticMedia: true` by default — update flags accurately for each video.
- **Community posts:** YouTube Data API v3 does not support creating or scheduling Community posts. Daily and weekly long-form builds now include `community_posts.json` with a release-day update and a poll intended for 24 hours after the video. Schedule these drafts manually in YouTube Studio against the video's final `publishAt` time; the pipeline does not claim or attempt to publish them.
- **Dry-run test anytime:**
  ```bash
  python3 scripts/youtube_upload.py --video renders/latest_short.mp4 \
    --episode-json build/current_episode/episode.json \
    --srt build/current_episode/captions.srt --dry-run
  ```

## Optional: Importing Onshape 3D CAD Assets into Remotion
1. In **Onshape**, open your Part Studio or Assembly → right-click tab → **Export**.
2. Choose **GLB / GLTF** (recommended, single file with materials) or **OBJ** (medium tessellation to keep headless rendering fast).
3. Put the exported file under `episodes/<episode>/public/models/<part>.glb`.
4. Load it inside Three.js / React Three Fiber with `useLoader(GLTFLoader, staticFile('models/<part>.glb'))`, apply your scene palette/bump texture, and verify contact shadow & `audit.mjs`.


## Active voice and tests
Voice generation uses Edge TTS from `brand.json` (`en-US-AndrewNeural`); no ElevenLabs secrets are used. Keep `voice.commercial_use_confirmed` false until licensing is confirmed, then change it to true. Run `python3 -m unittest tests/test_growth_pipeline.py -v` from the repository root.
