# Reference library

This folder is the single home for creative references used by the Shorts pipeline.

## Folder map

- `videos/` — owner-supplied reference MP4s, their manifest, and the mandatory style guide. MP4 binaries are Git LFS objects; see `videos/manifest.json` for the four expected paths and checksums.
- `skills/` — reusable production skills and technical references. Keep these separate from creative video examples.

## Required usage

- Script generation and scene/asset planning must read `videos/REFERENCE_STYLE_GUIDE.md` for every episode.
- Treat the four MP4s as examples of storytelling, pacing, visual composition, camera language, lighting and depth only. Create original stories and shots; never copy footage, dialogue, characters, branding or exact compositions.
- Technical rendering/QA instructions belong under `skills/`; do not mix them into the MP4 folder.
- If the MP4 LFS objects are not hydrated, use the written style guide and report that the binary references were unavailable. Never claim the MP4s were inspected at runtime.
- Keep existing pipeline tracks, schedules, QA gates and private-upload safeguards unchanged.

## Canonical creative playbook

See [REFERENCE_VIDEO_PLAYBOOK.md](REFERENCE_VIDEO_PLAYBOOK.md).
