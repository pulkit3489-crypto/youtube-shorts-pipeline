# Channel Automation Rules

These rules apply whenever generating, rendering, scheduling, or uploading episodes for this channel:

1. **AI & Monetization Compliance**
   - Keep episodes original and transformative (unique scripting, custom animated visuals, verified facts) rather than repetitive/mass-produced templates.
   - Keep `containsSyntheticMedia: true` enabled by default in `scripts/youtube_upload.py` to disclose realistic altered or synthetic media properly (disclosure itself does not disqualify original content from monetization, while nondisclosure can risk penalties or removal).
   - Verify facts in `topics.json` (`facts_to_verify_before_publish`) and confirm voice commercial licensing (`brand.json` -> `voice.commercial_use_confirmed: true`) before publishing publicly.

2. **Delayed Comments (No Instant Replies)**
   - Never auto-reply immediately to viewer comments. Wait until comments are older than the configured delay window (`COMMENT_MIN_AGE_MIN=60` default for viewer replies; randomized `COMMENT_DELAY_MIN_SEC=180` to `COMMENT_DELAY_MAX_SEC=600`, i.e., 3–10 minutes, before posting the episode's top-level `first_comment`, or `--skip-comment` for manual posting/pinning).
   - Cap automated comment replies per day (default 10 max) to protect YouTube API quota (`comments.insert` = 50 units each).

3. **Jittered Daily Publish Time**
   - Do not publish at the exact same minute every day (vary in a **5–15 minute gap**, e.g., 9:05, 9:10, 9:14 AM IST instead of 9:00 AM sharp).
   - `scripts/run_daily.sh` uses `PUBLISH_JITTER_MIN_MIN=5` and `PUBLISH_JITTER_MAX_MIN=15` to pass a randomized future `status.publishAt` UTC timestamp to YouTube Data API v3 (`videos.insert`).
   - Note: `publishAt` requires `privacyStatus: "private"` until the scheduled time; unverified OAuth apps may still lock uploads to `private` until YouTube API audit approval.

4. **Security & Secrets**
   - Never hardcode API keys or OAuth tokens in Git, chat, or `brand.json`. Keep them in `.env`, GitHub Secrets, or GCP Secret Manager.

5. **Character Consistency & NPC Separation (`assets/references/kiggy_reference.jpg`)**
   - **Kiggy** keeps one locked signature look across **both** tracks (`physics` and `weird_rules`), adapted into our 2.5D Hybrid thick-outlined cartoon style: spiky golden-blonde hair (`#F5D245`), forest-green & light-lime varsity jacket (`#1E6B38` / `#92C96B`) with the left-chest kiwi slice patch, blue denim jeans (`#2D558A`), and black-and-white sneakers.
   - **Background / NPC characters** must never share Kiggy's spiky golden-blonde hair, green/lime varsity jacket, or kiwi patch. Dress every NPC in script-appropriate clothing (aprons, coats, suits, overalls, uniforms, vests) using muted contrasting palettes (`slate`, `taupe`, `burgundy`, `navy`, `ochre`, `grey`, `brown`) so Kiggy pops immediately in every frame.

6. **Dual-Track Content & Mood-Matched Music**
   - **Track 1 (`physics`, `topics.json`):** Real engineering/physics Shorts (`"Looks Stupid. Works."`). Default music mood: `curious`.
   - **Track 2 (`weird_rules`, `weird_rules_topics.json`):** Original fictional Shorts starring **Kiggy** across **all emotional tones** (`comedy`, `emotional`, `bittersweet`, `horror`, `thriller`). Use reference stories ONLY for pacing, stakes, and emotional weight — never repeat or write related plots.
   - `scripts/generate_episode.py --track auto` alternates daily between `physics` and `weird_rules` (1 Short/day total at `03:00 UTC` ≈ 3–4 Physics Shorts/week + 3–4 Weird Rules Shorts/week; pass `--track physics` or `--track weird_rules` for targeted runs).
   - `scripts/build_edge_tts.py --mood <mood>` synthesizes a matching copyright-free procedural music bed (`curious`, `comedy`, `emotional`, `horror`, `thriller`, `bittersweet`) normalized to `-14 LUFS`.
