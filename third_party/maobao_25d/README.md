# Maobao 2.5D integration

This folder vendors the upstream Maobao renderer and layer verifier under the
upstream MIT license. Source: https://github.com/maobao-ai/banana3-25d-parallax

## Scope and limitation

The vendored renderer performs actual depth-plane perspective warping, camera
movement and MP4 rendering. It does **not** generate RGBA layers. Upstream's
Antigravity/Nano Banana 3 agent step is not a callable GitHub Actions API, so
this integration accepts layer images prepared by an upstream/compatible asset
stage. It does not claim that Nano Banana generation is automated.

## Manifest

Pass a JSON file to scripts/run_maobao_parallax.py:

```json
{
  "scenes": [{
    "scene_id": "shot-01",
    "narration": "The ball cuts through the air.",
    "layer_dir": "layers/shot-01",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "duration": 3.0,
    "camera": {"preset": "push_in"},
    "layers": [
      {"file": "background.png", "z": 1800},
      {"file": "midground.png", "z": 1100},
      {"file": "foreground.png", "z": 500}
    ]
  }]
}
```

Layers are listed back-to-front and must be 3–6 images with unique positive
depth values. The first layer is the opaque background; subsequent layers are
alpha-composited. Supported cameras: figure8_loop, push_in, pull_out,
pan_drift, dolly_zoom, aerial_roll.

Install optional renderer dependencies with:
`pip install -r third_party/maobao_25d/requirements.txt`

Run:
`python scripts/run_maobao_parallax.py --manifest build/current_episode/parallax_scenes.json --output-dir build/current_episode/maobao`

The adapter emits per-scene MP4s, Maobao keyframe QA sheets and
maobao_report.json. This first integration stage is deliberately isolated from
the final Remotion composition until scene layer generation and compositing
contracts are connected and verified. It never changes the YouTube upload gate.
