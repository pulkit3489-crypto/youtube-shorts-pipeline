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
   - Publish three Shorts daily at the routine's `00:00`, `08:00`, and `16:00 UTC` build slots, while retaining the Tuesday/Wednesday `04:00 UTC` long-form draft workflow. Do not publish at the exact same minute each run.
   - `scripts/run_daily.sh` defaults to a randomized **12–28 minute** publish delay when the uploader schedules the video.
   - `PUBLISH_JITTER_MIN_MIN` and `PUBLISH_JITTER_MAX_MIN` can override the window; the uploader sets a randomized future `status.publishAt` UTC timestamp when privacy is `public`.
   - Note: `publishAt` requires `privacyStatus: "private"` until the scheduled time; unverified OAuth apps may still lock uploads to `private` until YouTube API audit approval.

4. **Community Posts**
   - Daily Short and weekly long-form builds include `community_posts.json` with a release-day update and a poll scheduled conceptually for 24 hours after the video release.
   - The YouTube Data API v3 does not support Community post creation or scheduling. Copy the drafts into YouTube Studio and set their publish times relative to the video's actual scheduled release; no Community post is published automatically.

5. **Security & Secrets**
   - Never hardcode API keys or OAuth tokens in Git, chat, or `brand.json`. Keep them in `.env`, GitHub Secrets, or GCP Secret Manager.

6. **Character Consistency & NPC Separation (`assets/references/kiggy_reference.jpg`)**
   - **Kiggy** keeps one locked signature look across **both** tracks (`physics` and `weird_rules`), adapted into our 2.5D Hybrid thick-outlined cartoon style: spiky golden-blonde hair (`#F5D245`), forest-green & light-lime varsity jacket (`#1E6B38` / `#92C96B`) with the left-chest kiwi slice patch, blue denim jeans (`#2D558A`), and black-and-white sneakers.
   - **Background / NPC characters** must never share Kiggy's spiky golden-blonde hair, green/lime varsity jacket, or kiwi patch. Dress every NPC in script-appropriate clothing (aprons, coats, suits, overalls, uniforms, vests) using muted contrasting palettes (`slate`, `taupe`, `burgundy`, `navy`, `ochre`, `grey`, `brown`) so Kiggy pops immediately in every frame.

7. **Dual-Track Content & Mood-Matched Music**
   - **Track 1 (`physics`, `topics.json`):** Real engineering/physics Shorts (`"Looks Stupid. Works."`). Default music mood: `curious`.
   - **Track 2 (`weird_rules`, `weird_rules_topics.json`):** Original fictional Shorts starring **Kiggy** across **all emotional tones** (`comedy`, `emotional`, `bittersweet`, `horror`, `thriller`). Use reference stories ONLY for pacing, stakes, and emotional weight — never repeat or write related plots.
   - Scheduled Shorts use Real Physics at `00:00 UTC`, Weird Rules at `08:00 UTC`, and an auto-selected track at `16:00 UTC`; `--track auto` selects by slot parity, while workflow-dispatch inputs can target either track.
   - `scripts/build_edge_tts.py --mood <mood>` synthesizes a matching copyright-free procedural music bed (`curious`, `comedy`, `emotional`, `horror`, `thriller`, `bittersweet`) normalized to `-14 LUFS`.
