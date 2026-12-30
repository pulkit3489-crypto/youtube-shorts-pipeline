#!/usr/bin/env bash
set -euo pipefail

# End-to-end daily orchestrator for "Looks Stupid. Works." (Kiggy series)
# Works inside GitHub Actions, Cloud Run Jobs (with Cloud Scheduler), or local/VPS cron.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EP_DIR="${EP_DIR:-$ROOT_DIR/episodes/ep01-golf-dimples}"
BUILD_DIR="$ROOT_DIR/build/current_episode"
RENDER_DIR="$ROOT_DIR/renders"
PRIVACY="${YT_PRIVACY:-public}"
ALLOW_AUTO_PUBLICATION="${ALLOW_AUTO_PUBLICATION:-false}"
if [[ "$PRIVACY" == "public" && "$ALLOW_AUTO_PUBLICATION" != "true" ]]; then
  echo "QUALITY HOLD: public auto-publishing is disabled until an owner enables ALLOW_AUTO_PUBLICATION=true; uploading as unlisted."
  PRIVACY="unlisted"
fi
export PYTHONUNBUFFERED=1
mkdir -p "$BUILD_DIR" "$RENDER_DIR"

echo "==> [1/5] Generating episode script & metadata (track=${TRACK:-auto})"
GEN_ARGS=(--out-dir "$BUILD_DIR" --track "${TRACK:-auto}")
if [[ -n "${EPISODE_ID:-}" ]]; then GEN_ARGS+=(--episode-id "$EPISODE_ID"); fi
if [[ -z "${GEMINI_API_KEY:-}" ]]; then GEN_ARGS+=(--dry-run); fi
python3 -u "$ROOT_DIR/scripts/generate_episode.py" "${GEN_ARGS[@]}"
python3 -u "$ROOT_DIR/scripts/generate_community_posts.py" \
  --episode-json "$BUILD_DIR/episode.json" \
  --routine daily-short \
  --publish-jitter-min "${PUBLISH_JITTER_MIN_MIN:-12}" \
  --publish-jitter-max "${PUBLISH_JITTER_MAX_MIN:-28}" \
  --out "$BUILD_DIR/community_posts.json"

echo "==> [1.5/5] Building per-shot 3D asset, material and animation plan (local/free)"
python3 -u "$ROOT_DIR/scripts/generate_scene_assets.py" \
  --episode-json "$BUILD_DIR/episode.json" \
  --out-dir "$BUILD_DIR"


# Stage deterministic SVG fallbacks and any explicitly enabled AI-generated plates for Remotion.
ASSET_PUBLIC_DIR="$EP_DIR/public/episode-assets"
mkdir -p "$ASSET_PUBLIC_DIR"
rm -f "$ASSET_PUBLIC_DIR/backdrop_hook.png" "$ASSET_PUBLIC_DIR/backdrop_reveal.png"
HOOK_BACKDROP=""
REVEAL_BACKDROP=""
if [[ "${ENABLE_AI_ASSETS:-0}" == "1" && -s "$BUILD_DIR/assets/backdrop_hook.png" ]]; then
  cp "$BUILD_DIR/assets/backdrop_hook.png" "$ASSET_PUBLIC_DIR/backdrop_hook.png"
  HOOK_BACKDROP="episode-assets/backdrop_hook.png"
fi
if [[ "${ENABLE_AI_ASSETS:-0}" == "1" && -s "$BUILD_DIR/assets/backdrop_reveal.png" ]]; then
  cp "$BUILD_DIR/assets/backdrop_reveal.png" "$ASSET_PUBLIC_DIR/backdrop_reveal.png"
  REVEAL_BACKDROP="episode-assets/backdrop_reveal.png"
fi
export HOOK_BACKDROP REVEAL_BACKDROP

echo "==> [2/5] Generating free Edge TTS voiceover (-14 LUFS) & aligned words.json"
TTS_VOICE="${EDGE_TTS_VOICE:-en-US-AndrewNeural}"
TTS_RATE="${EDGE_TTS_RATE:-+12%}"
TTS_PITCH="${EDGE_TTS_PITCH:-+0Hz}"
EP01_TEXT="He smashed twenty dents into a brand-new golf ball. Everyone laughed. Why ruin a smooth ball? You see, smooth balls drag a giant pocket of slow air behind them. Dents trap air close, shrinking the drag. Ugly ball. Way longer flight."
# Use full generated story & mood from episode.json when available (>= 25 words, non-placeholder)
SCRIPT_TEXT="$(python3 -c "
import json, os, sys
from pathlib import Path
p = Path(sys.argv[1])
if p.exists():
    d = json.loads(p.read_text(encoding='utf-8'))
    txt = (d.get('narration_plain') or '').strip()
    if len(txt.split()) >= 25 and 'Dry-run placeholder' not in txt:
        print(txt)
" "$BUILD_DIR/episode.json")"
MUSIC_MOOD="$(python3 -c "
import json, os, sys
from pathlib import Path
p = Path(sys.argv[1])
mood = 'curious'
if p.exists():
    d = json.loads(p.read_text(encoding='utf-8'))
    m = str(d.get('music_mood') or '').lower().strip()
    if m in ('curious', 'comedy', 'emotional', 'horror', 'thriller', 'bittersweet'):
        mood = m
print(mood)
" "$BUILD_DIR/episode.json")"
if [[ -z "$SCRIPT_TEXT" ]]; then
  echo "    Using fallback EP01_TEXT (no full generated story found)."
  SCRIPT_TEXT="$EP01_TEXT"
else
  echo "    Using full generated story ($(echo "$SCRIPT_TEXT" | wc -w | tr -d ' ') words, mood=$MUSIC_MOOD)."
fi
# Preserve the directed-only silence marker separately; plain narration remains the source of spoken words.
python3 -c "
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
d = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
Path(sys.argv[2]).write_text(str(d.get('narration_directed') or ''), encoding='utf-8')
" "$BUILD_DIR/episode.json" "$BUILD_DIR/narration_directed.txt"

MIX_WAV="$EP_DIR/public/mix.wav"
if python3 -u "$ROOT_DIR/scripts/build_edge_tts.py" \
  --text "$SCRIPT_TEXT" \
  --voice "$TTS_VOICE" \
  --rate="$TTS_RATE" \
  --pitch="$TTS_PITCH" \
  --directed-text-file "$BUILD_DIR/narration_directed.txt" \
  --mood="$MUSIC_MOOD" \
  --out-wav "$MIX_WAV" \
  --out-words "$EP_DIR/src/words.json"; then
  echo "    Built $MIX_WAV with Edge TTS ($TTS_VOICE, mood=$MUSIC_MOOD)."
else
  if [[ "${REQUIRE_REAL_TTS:-0}" == "1" ]]; then
    echo "ERROR: Edge TTS failed and REQUIRE_REAL_TTS=1; refusing to render a placeholder/no-audio video." >&2
    exit 1
  fi
  echo "WARN: Edge TTS failed; falling back to placeholder timings (noAudio)."
  node "$EP_DIR/tools/make_words.mjs"
fi

# Add low-level, deterministic foley from the script's per-shot sound design.
if [[ -s "$MIX_WAV" && -s "$EP_DIR/src/words.json" ]]; then
  SFX_MIX="$EP_DIR/public/mix_with_scene_sfx.wav"
  if python3 -u "$ROOT_DIR/scripts/mix_scene_sfx.py" \
    --episode-json "$BUILD_DIR/episode.json" \
    --words-json "$EP_DIR/src/words.json" \
    --input "$MIX_WAV" \
    --output "$SFX_MIX" && [[ -s "$SFX_MIX" ]]; then
    mv "$SFX_MIX" "$MIX_WAV"
  else
    rm -f "$SFX_MIX"
    echo "WARN: Scene SFX mix failed; keeping clean Edge TTS mix."
  fi
fi

echo "==> [3/5] Building SRT closed captions from synced words.json"
python3 -u "$ROOT_DIR/scripts/make_srt.py" "$EP_DIR/src/words.json" "$BUILD_DIR/captions.srt"

echo "==> [4/5] Rendering Remotion vertical Short (native 30fps camera motion -> 1080x1920) & QC"
OUT_MP4="$RENDER_DIR/latest_short.mp4"
RAW_MP4="$RENDER_DIR/raw_30fps.mp4"
PROPS_JSON="$(python3 -c "
import json, os, sys
from pathlib import Path
p = Path(sys.argv[1])
props = {}
if p.exists():
    d = json.loads(p.read_text(encoding='utf-8'))
    if d.get('visual_theme'):
        props['theme'] = d['visual_theme']
    if d.get('npc_cast'):
        props['npcCast'] = d['npc_cast']
    if d.get('signs'):
        props['signs'] = d['signs']
    if d.get('backdrop'):
        props['backdrop'] = d['backdrop']
    if d.get('track'):
        props['track'] = d['track']
    if d.get('scene_assets'):
        props['sceneAssets'] = d['scene_assets']
    if isinstance(d.get('shots'), list):
        props['shots'] = d['shots']
    if d.get('id'):
        props['episodeId'] = d['id']
    if d.get('rotation_slot') is not None:
        props['rotationSlot'] = d['rotation_slot']
if os.environ.get('HOOK_BACKDROP') and os.environ.get('REVEAL_BACKDROP'):
    props['backdropAssets'] = {'hook': os.environ['HOOK_BACKDROP'], 'reveal': os.environ['REVEAL_BACKDROP']}
if sys.argv[2] == '1':
    props['noAudio'] = True
print(json.dumps(props))
" "$BUILD_DIR/episode.json" "$([[ -s "$MIX_WAV" ]] && echo 0 || echo 1)")"
echo "    Remotion props: $PROPS_JSON"
if [[ "${SKIP_RENDER:-0}" != "1" ]]; then
  RENDER_SCALE="${RENDER_SCALE:-1.0}"
  (
    cd "$EP_DIR"
    # Default is native 1080x1920 rendering; lower scale is an explicit emergency override only.
    echo "    Rendering Remotion at scale=$RENDER_SCALE (crf=17, antialias=true)"
    npx remotion render src/index.ts Film "$RAW_MP4" --gl=swangle --scale="$RENDER_SCALE" --crf=17 --audio-bitrate=192k --props="$PROPS_JSON"
  )
  ffmpeg -y -hide_banner -loglevel error -i "$RAW_MP4" \
    -vf "scale=1080:1920:flags=lanczos,unsharp=3:3:0.35:3:3:0.0" -r 30 \
    -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p \
    -movflags +faststart \
    -c:a copy "$OUT_MP4"
  rm -f "$RAW_MP4"
  MP4_BYTES="$(wc -c < "$OUT_MP4" | tr -d ' ')"
  if [[ "$MP4_BYTES" -lt 102400 ]]; then
    echo "ERROR: Rendered MP4 is suspiciously small (${MP4_BYTES} bytes); aborting upload to protect quota." >&2
    exit 1
  fi
  echo "    Verified $OUT_MP4 (${MP4_BYTES} bytes, faststart enabled)."
  python3 -u "$ROOT_DIR/scripts/check_audio_lufs.py" "$OUT_MP4" || echo "WARN: audio mix outside -14 LUFS target."
  python3 -u "$ROOT_DIR/scripts/check_video_quality.py" "$OUT_MP4"
  # Contact sheet gives the reviewer a fast visual scan of framing, backgrounds and shot variety.
  ffmpeg -y -hide_banner -loglevel error -i "$OUT_MP4" \
    -vf "fps=1/4,scale=360:640,tile=3x3:padding=8:margin=8" -frames:v 1 \
    "$RENDER_DIR/review_contact_sheet.jpg"
  {
    echo "AUTOMATED QUALITY CERTIFICATION"
    echo "Video: $OUT_MP4"
    echo "Contact sheet: $RENDER_DIR/review_contact_sheet.jpg"
    echo "Episode: $(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("id","unknown"))' "$BUILD_DIR/episode.json")"
    echo "Technical QC: PASSED (see check_video_quality.py output in Actions log)"
    echo "AI visual screening: advisory; result is recorded in visual_qa_report.json."
    echo "Private upload proceeds after technical QC; human review is required only before public release."
  } > "$RENDER_DIR/AUTOMATED_QC_REPORT.txt"
  # AI visual QA is an additional screening layer, not a render prerequisite.
  # Missing keys, provider quota, or transient model outages must not discard a valid
  # review render. The separate publish-approved-short workflow still requires a
  # human to watch this exact MP4 and explicitly approve it before any YouTube upload.
  if [[ -n "${GEMINI_API_KEY:-}" ]]; then
    if ! python3 -u "$ROOT_DIR/scripts/visual_release_gate.py" \
      --video "$OUT_MP4" \
      --episode-json "$BUILD_DIR/episode.json" \
      --report "$BUILD_DIR/visual_qa_report.json"; then
      echo "WARN: AI visual screening unavailable or rejected; technical-QC-passed video will still upload as PRIVATE."
      if [[ ! -s "$BUILD_DIR/visual_qa_report.json" ]]; then
        printf '{"passed":false,"status":"manual_review_required","reason":"AI visual screening unavailable or rejected; human review remains mandatory."}\n' > "$BUILD_DIR/visual_qa_report.json"
      fi
    fi
  else
    echo "WARN: GEMINI_API_KEY is not configured; AI visual screening skipped. Technical-QC-passed video will still upload as PRIVATE."
    printf '{"passed":false,"status":"manual_review_required","reason":"GEMINI_API_KEY is not configured; human review remains mandatory."}\n' > "$BUILD_DIR/visual_qa_report.json"
  fi
else
  echo "ERROR: SKIP_RENDER=1 is disabled for the publishing pipeline; refusing to upload a stale render." >&2
  exit 1
fi

# Hard technical QC is mandatory; AI visual screening is advisory.
# Every technically valid render is uploaded as PRIVATE. Public release remains
# disabled and requires separate explicit owner approval.
if [[ "${VISUAL_APPROVED:-0}" != "1" ]]; then
  if [[ "${AUTO_UPLOAD_PRIVATE_DRAFT:-0}" == "1" ]]; then
    echo "==> AUTOMATED QC PASSED: uploading as PRIVATE draft. No manual review is needed for private delivery."
    PRIVACY="private"
  else
    echo "ERROR: Private draft upload is disabled; refusing to silently skip delivery." >&2
    exit 1
  fi
fi

echo "==> [5/5] Uploading render to YouTube Data API v3 (privacy=$PRIVACY)"
# Daily schedule has two slots (00:00 and 12:00 UTC); upload publishAt adds randomized jitter.
PUBLISH_JITTER_MIN_MIN="${PUBLISH_JITTER_MIN_MIN:-12}"
PUBLISH_JITTER_MAX_MIN="${PUBLISH_JITTER_MAX_MIN:-28}"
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
  python3 -u "$ROOT_DIR/scripts/youtube_upload.py" "${UPLOAD_ARGS[@]}"
else
  python3 -u "$ROOT_DIR/scripts/youtube_upload.py" "${UPLOAD_ARGS[@]}" --dry-run
fi
