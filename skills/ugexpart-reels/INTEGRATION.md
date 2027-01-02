# Integration with `youtube-shorts-pipeline`

Source skill: [`rupu4086-cpu/ugexpart-reels`](https://github.com/rupu4086-cpu/ugexpart-reels)

This skill is installed at `skills/ugexpart-reels/` alongside the existing `skills/wiggy-kiwi-script-skill/`. It adds a **Hindi 2D animated Reels & long-form documentary renderer** (9:16 vertical or 16:9 horizontal, 24 fps, Devanagari ASS subtitles, synthesized music/effects) without changing the daily English Remotion pipeline.

## Run in GitHub Actions (Manual)

1. Open **Actions → UGEXPART Hindi 2D Reel (Manual) → Run workflow**.
2. Set `film_json` (defaults to `skills/ugexpart-reels/examples/rail.json`).
3. Keep `draft: true` for a fast silent preview, or set `draft: false` once your `film.json` includes an aligned `voice` track.
4. Download the rendered MP4 from the run's artifact (`ugexpart-reel-<run_id>`).

## Run Locally

Install the system dependencies on Ubuntu/Debian:

```bash
sudo apt-get update && sudo apt-get install -y \
  ffmpeg fontconfig fonts-noto-core python3-cairo python3-numpy python3-scipy
```

Run the included 12-second silent example:

```bash
/usr/bin/python3 skills/ugexpart-reels/scripts/story.py \
  skills/ugexpart-reels/examples/rail.json build/ugexpart_reel --draft
```

For full production guides, custom scene artwork (`scripts/scenes.py`), and long-form chapter planning, see [`references/long-form.md`](references/long-form.md) and [`SKILL.md`](SKILL.md).
