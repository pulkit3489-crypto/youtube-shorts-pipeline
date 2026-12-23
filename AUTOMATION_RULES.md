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
