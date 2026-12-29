# Optional 3Blue1Brown ManimGL scene assets

This folder uses the original **3b1b/manim (ManimGL)** engine, not Manim Community Edition. It is an optional specialist renderer for short physics/math inserts. Remotion 4 + Three.js remains the primary video renderer and final compositor.

## Where it fits

- Use ManimGL for force arrows, trajectories, diagrams, equations and physics visualisations.
- Keep Kiggy, story environments, captions, voice, music and final assembly in Remotion.
- ManimGL output is an MP4 asset that can be placed in the episode's Remotion public assets.
- It is not installed in the normal daily render workflow, so scheduled runs do not gain a large graphics dependency.
- Rendering is CPU/GPU intensive; use the GitHub Actions smoke test rather than the low-spec Windows laptop when needed.

## Install on Windows

From the repository root, in PowerShell:

```powershell
py -3.11 -m venv .venv-manimgl
.\.venv-manimgl\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r manim\requirements.txt
manimgl --help
```

The original ManimGL engine has native graphics dependencies. On Linux runners, install FFmpeg, Cairo/Pango, OpenGL and a virtual display before installing the Python requirement.

## Render the included portrait test scene

```powershell
python scripts\render_manim_asset.py --scene manim\scenes\physics_insert.py --class-name PhysicsInsert --output build\manim\physics_insert.mp4
```

Expected output: portrait MP4, 1080x1920 at 30fps. The adapter calls the original `manimgl` command, not `python -m manim`.

## GitHub Actions test

Open **Actions → Optional ManimGL (3b1b) Asset Smoke Test → Run workflow**. It installs the optional dependencies, renders the sample scene and verifies the MP4 dimensions/frame rate. This workflow is separate from the scheduled Shorts pipeline and never publishes to YouTube.

## Pipeline guardrails

- Keep ManimGL optional and isolated from root `requirements.txt`.
- Only use it for scenes whose brief explicitly calls for a technical/physics insert.
- Remotion remains responsible for final composition, character animation, backgrounds, narration, captions and sound.
- Run generated inserts through the existing quality checks and human visual review before any publishing approval.
