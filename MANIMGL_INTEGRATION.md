# Optional ManimGL integration (3b1b/manim)

This repository now has an **optional** adapter for the original 3Blue1Brown ManimGL engine (`3b1b/manim`). It is not Manim Community Edition. The PyPI package is `manimgl`, and the command is `manimgl` (not `python -m manim`). See the [official repository](https://github.com/3b1b/manim) and [installation guide](https://3b1b.github.io/manim/getting_started/installation.html).

## How it fits the pipeline

- Remotion 4 + Three.js remains the only primary composition/rendering stack.
- ManimGL is an opt-in specialist renderer for short explanatory inserts: force arrows, trajectories, diagrams, equations and physics visualisations.
- Render ManimGL inserts to MP4, then place the resulting file in the episode's Remotion public assets and reference it from the composition. It does not replace characters, backgrounds, voice, captions, music or final Remotion assembly.
- The standard `requirements.txt` and daily render workflow do **not** install ManimGL. This avoids adding a large graphics dependency or extra setup to every scheduled run.

## Install (only when you need a ManimGL insert)

Linux/Ubuntu:

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg libpango1.0-dev pkg-config libgl1-mesa-dev xvfb
python -m pip install -r requirements-manim.txt
```

Windows requires FFmpeg and a compatible LaTeX distribution for TeX-based formula rendering; Pango/OpenGL dependencies may need separate setup. LaTeX is optional for scenes that use ordinary text and shapes.

## Render the included smoke-test scene

```bash
python scripts/render_manim_asset.py \
  --scene manim_assets/scenes/physics_demo.py \
  --class-name PhysicsDemo \
  --output out/manim/physics_demo.mp4
```

The adapter invokes the ManimGL CLI (`manimgl <scene.py> <SceneClass> -w`), finds the newly rendered MP4 under ManimGL's media output folder and copies it to the requested output path. On headless Linux, run it under `xvfb-run -a`.

## GitHub Actions smoke test

Use **Actions → Optional ManimGL Asset Test → Run workflow**. It installs the optional system/Python dependencies, renders the sample scene in a virtual display, and uploads the MP4 as a short-lived review artifact. It does not publish to YouTube and does not run as part of the daily Remotion schedule.
