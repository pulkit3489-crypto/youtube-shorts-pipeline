# Visual release gate (mandatory)

## Why this exists

Technical checks cannot judge whether a character looks dimensional, whether the shot matches the story, or whether a scene is visually broken. A passing MP4 probe is not proof of a good Short.

## Scheduled workflow behavior

`.github/workflows/daily-short.yml` now renders the Short, runs technical QC, creates a contact sheet and writes `renders/VISUAL_REVIEW_REQUIRED.txt`. It uploads a 7-day review artifact named `daily-short-<run_id>`.

It does **not** upload, schedule, or publish the video. The runner exits before the YouTube upload step unless `VISUAL_APPROVED=1` is explicitly supplied. The scheduled workflow hard-codes this to `0`.

## Required human review

Download the artifact from the completed render workflow. Watch the entire `renders/latest_short.mp4`; the contact sheet is only a quick scan and is not a substitute for watching the clip.

Reject the render if any of these fail:

- Kiggy's face, hair silhouette, jacket, shirt, trousers and shoes remain consistent with the master character.
- Character is visibly dimensional and performs actions; it must not look like a static flat cut-out.
- The opening frame has clear subject framing; no cropped heads/bodies, tiny characters, or accidental board/panel dominating the shot.
- Every scene's location, props and background match the actual narration and episode shot plan. No random placeholder writing, unrelated signs or blank/white/grey plates.
- Backgrounds have foreground/midground/background separation and meaningful depth. Environmental motion is visible where the scene calls for it.
- Camera framing and angle vary intentionally with the action; no repetitive distant overhead shots.
- Captions are readable phrase-level captions, correctly timed and safely inside the vertical frame.
- Voice, music and effects are audible, synchronized and not clipping.
- Final file is 1080x1920, 30fps, has audio, and passes `scripts/check_video_quality.py`.

If a render fails, do not approve it. Fix the source and render a new artifact.

## Publish the exact reviewed artifact

1. Open the successful render workflow run and note its numeric run ID.
2. Download its `daily-short-<run_id>` artifact and watch the complete MP4.
3. Open **Actions → Publish visually approved Short → Run workflow**.
4. Enter that exact source run ID, check the confirmation only after the full video has passed the checklist, and choose visibility.
5. The approval workflow downloads the artifact from that run, re-runs technical QC on that exact MP4, and only then calls the uploader with `--visual-approved`.

The uploader independently refuses public uploads unless `--visual-approved` is present. Do not use that flag for an unreviewed file.

Artifacts expire after 7 days. If the video is rejected, do not run the publish workflow; fix and render again.

## What automation can and cannot guarantee

The automated gate verifies file integrity, dimensions, frame rate, duration and audio sanity. The contact sheet helps spot obvious visual defects. It cannot reliably certify character identity, cinematic depth, narrative relevance, or animation quality without a reliable vision-review system. The complete human watch is therefore mandatory before public release.
