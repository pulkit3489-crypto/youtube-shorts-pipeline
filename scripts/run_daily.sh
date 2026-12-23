#!/usr/bin/env bash
set -euo pipefail

# End-to-end daily orchestrator for "Looks Stupid. Works." (Pip series)
# Works inside GitHub Actions, Cloud Run Jobs (with Cloud Scheduler), or local/VPS cron.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EP_DIR="${EP_DIR:-$ROOT_DIR/episodes/ep01-golf-dimples}"
BUILD_DIR="$ROOT_DIR/build/current_episode"
RENDER_DIR="$ROOT_DIR/renders"
PRIVACY="${YT_PRIVACY:-private}"
mkdir -p "$BUILD_DIR" "$RENDER_DIR"

echo "==> [1/5] Generating episode script & metadata"
GEN_ARGS=(--out-dir "$BUILD_DIR")
if [[ -n "${EPISODE_ID:-}" ]]; then GEN_ARGS+=(--episode-id "$EPISODE_ID"); fi
if [[ -z "${GEMINI_API_KEY:-}" ]]; then GEN_ARGS+=(--dry-run); fi
python3 "$ROOT_DIR/scripts/generate_episode.py" "${GEN_ARGS[@]}"

echo "==> [2/5] Building word timings & SRT captions"
node "$EP_DIR/tools/make_words.mjs"
python3 "$ROOT_DIR/scripts/make_srt.py" "$EP_DIR/src/words.json" "$BUILD_DIR/captions.srt"

echo "==> [3/5] Optional: ElevenLabs TTS + Whisper alignment"
echo "    (Wire tools/gen_take.mjs + tools/transcribe.py once ELEVENLABS_API_KEY & VOICE_ID are set.)"

echo "==> [4/5] Rendering Remotion vertical Short (1080x1920 @ 30fps) & QC"
OUT_MP4="$RENDER_DIR/latest_short.mp4"
if [[ "${SKIP_RENDER:-0}" != "1" ]]; then
  (
    cd "$EP_DIR"
    npx remotion render src/index.ts Film "$OUT_MP4" --gl=swangle --crf=17 --props='{"noAudio":true}'
  )
  python3 "$ROOT_DIR/scripts/check_audio_lufs.py" "$OUT_MP4" || echo "WARN: audio mix missing or outside -14 LUFS target."
else
  echo "    SKIP_RENDER=1 set; skipping render step."
fi

echo "==> [5/5] Uploading to YouTube Data API v3 (privacy=$PRIVACY)"
PUBLISH_JITTER_MIN_MIN="${PUBLISH_JITTER_MIN_MIN:-5}"
PUBLISH_JITTER_MAX_MIN="${PUBLISH_JITTER_MAX_MIN:-15}"
COMMENT_DELAY_MIN_SEC="${COMMENT_DELAY_MIN_SEC:-180}"
COMMENT_DELAY_MAX_SEC="${COMMENT_DELAY_MAX_SEC:-600}"

UPLOAD_ARGS=(
  --video "$OUT_MP4"
  --episode-json "$BUILD_DIR/episode.json"
  --srt "$BUILD_DIR/captions.srt"
  --privacy "$PRIVACY"
  --publish-jitter-min-min "$PUBLISH_JITTER_MIN_MIN"
  --publish-jitter-max-min "$PUBLISH_JITTER_MAX_MIN"
  --comment-delay-min-sec "$COMMENT_DELAY_MIN_SEC"
  --comment-delay-max-sec "$COMMENT_DELAY_MAX_SEC"
)
if [[ -n "${YOUTUBE_REFRESH_TOKEN:-}" && -f "$OUT_MP4" ]]; then
  python3 "$ROOT_DIR/scripts/youtube_upload.py" "${UPLOAD_ARGS[@]}"
else
  python3 "$ROOT_DIR/scripts/youtube_upload.py" "${UPLOAD_ARGS[@]}" --dry-run
fi
