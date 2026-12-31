# Maobao 2.5D Parallax Integration

## Verified upstream boundary

The upstream `maobao-ai/banana3-25d-parallax` project contains:
- `scripts/render_25d_parallax.py`: JSON-configured multi-plane RGBA renderer with six camera presets.
- `scripts/verify_layers.py`: RGBA layer alignment, pixel-grafting and image-fidelity QA.
- Python dependencies: Pillow, NumPy and OpenCV; MP4 output also requires FFmpeg.
- MIT license.

Its automated layer extraction workflow is specifically written for Antigravity's built-in Nano Banana 3 image-generator. That service is not exposed as a normal GitHub Actions API in this repository, so GitHub Actions must not pretend it can run that extraction stage.

## Safe integration design

1. Keep Remotion as the final composition, narration, captions, character animation and audio renderer.
2. Use Maobao's renderer only for a scene that has already been decomposed into aligned transparent PNG layers.
3. Run layer verification before parallax rendering; reject missing, non-RGBA, mismatched-size or insufficient-layer inputs.
4. Render each eligible scene to a temporary clip, then pass it to Remotion as a background plate. Never replace the full episode render automatically.
5. Keep the feature disabled unless an explicit per-scene manifest and layer files are present.
6. Keep the existing visual release gate fail-closed. A parallax render is not a QA pass; the finished Short must still independently meet the existing visual threshold.
7. Do not alter track selection, the two daily schedule slots, or YouTube privacy behaviour.

## Current compatibility finding

The repository's production renderer is Remotion with React Three Fiber and Three.js. Maobao's renderer is a separate Python/OpenCV/FFmpeg renderer, not a Three.js plugin. The compatible boundary is therefore an offline per-scene plate rendered from supplied RGBA layers, not a direct Three.js module import.

## Inputs still required before automatic activation

- A scene-specific layer manifest and transparent PNG layers. The upstream Nano Banana 3 extraction cannot currently be called directly from GitHub Actions.
- Reference videos from the owner to decide which story track should remain. Neither Physics nor Weird Rules should be deleted or disabled before that comparison.
- A Google Drive folder link and a supported access method before Drive ingestion can be configured. Do not put public or private Drive URLs, OAuth tokens, or service-account credentials in source code; credentials belong in GitHub Actions secrets.

## Test and rollout

Start with one non-publishing preview scene. Compare the original Remotion plate and the parallax plate for framing, edge gaps, subject identity and story match. Then render a short preview and run the existing visual release gate. Enable production use only after the rendered Short passes the existing gate; never lower or bypass the threshold to force an upload.
