# Agnes Video pilot (Wiki Kiwi)

## Selected project

The pilot uses the Agnes Video API workflow documented by [lcy362/agnes-video-generator](https://github.com/lcy362/agnes-video-generator) and its MIT-licensed client implementation. We are **not** vendoring the full application or replacing Remotion.

Why this choice:
- It supports text-to-video, image-to-video, reference images, first/last frames and multi-shot story generation.
- Its current documentation describes the free `agnes-video-2.5-flash` model at 720P and 4–12 seconds per clip.
- The API client documents queue-full handling, task polling, and a known 9:16 rotation defect. This is why the integration starts as a one-shot pilot rather than being enabled in scheduled publishing.
- Older ViMax-Agnes examples use `agnes-video-v2.0`; the newer upstream project's behavior notes say that model was removed from its model catalogue. Do not copy that old model default.

## What is added

`scripts/agnes_video_pilot.py` generates **one scene clip only** from:
- the existing `episode.json` shot instructions;
- a user-supplied Kiggy front-view master reference image and optional back-view reference image;
- the Agnes reference-video mode.

It writes the clip under `build/agnes-pilot/`, checks that the output container is portrait, and stops. It does not touch the production renderer, publishing workflow, captions, narration, or upload schedule.

## Setup

1. Create an Agnes API key from the official Agnes platform.
2. Add it to GitHub repository secrets as `AGNES_API_KEY` (or export it locally). Never commit the key or paste it into chat.
3. Ensure `ffprobe` is available (it is installed in the current daily workflow through ffmpeg).
4. Run a dry-run first:

```bash
python scripts/agnes_video_pilot.py \
  --episode-json build/current_episode/episode.json \
  --reference-image path/to/kiggy-master.png \
  --shot 1 --dry-run
```

Then generate exactly one clip:

```bash
AGNES_API_KEY="$AGNES_API_KEY" python scripts/agnes_video_pilot.py \
  --episode-json build/current_episode/episode.json \
  --reference-image path/to/kiggy-master.png \
  --shot 1 --seconds 5
```

The script makes one image-hosting call per supplied reference image and one video-generation task, then polls that task. If interrupted, the upstream task may still be running; check its status before submitting again.

## Important limitations

- The Flash video model is documented as 720P, not native 1080×1920. Remotion would still need to compose/upscale the final Short.
- Agnes reference mode is not a guarantee of exact face/outfit consistency. The pilot must be visually reviewed.
- The upstream project's own behavior notes document a 9:16 orientation defect in some 2.5 Flash outputs. This pilot checks the output dimensions and deliberately fails if the container is landscape, but dimension checks alone cannot detect every rotated-content defect. Inspect the actual clip.
- Agnes may return queue-full / busy errors. A free model does not mean unlimited capacity or guaranteed immediate generation.
- The front/back image pair is not converted into a rigged 3D model. Agnes generates video from image references; it is not a 3D character-rigging system.

## Production promotion gate

Do not set this pilot to run in `daily-short.yml` until a human has reviewed at least one full test clip for:
1. Kiggy face, hair silhouette, jacket, shirt, trousers and shoes staying recognizably consistent;
2. full-body action matching the shot prompt (not a still pose or cut-out);
3. correct 9:16 orientation and usable framing;
4. scene/environment matching the script, without random text boards;
5. acceptable motion quality and no severe morphing/flicker.

Only after those checks should a separate PR connect approved Agnes clips to Remotion. The existing Remotion path remains the production fallback.
