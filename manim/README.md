# Optional Manim scene assets

Manim Community Edition is an **optional insert generator**, not a replacement for Remotion.
Use it for short physics diagrams, force arrows, timelines, mechanisms and other explanatory
shots. Keep the main character, story environments, captions, voice, music and final assembly
in the existing Remotion pipeline.

## Compatibility decision

- Compatible with the current Python 3.12 + FFmpeg + GitHub Actions environment as an isolated,
  opt-in renderer. It emits MP4 that Remotion/FFmpeg can consume.
- Not suitable for replacing all scenes: Manim is strongest at designed diagrams and mathematical
  motion, not expressive character acting or rich cinematic environments.
- It is **not installed in the normal pipeline** and does not increase every scheduled run's
  dependency time or resource use.
- The example is portrait 1080x1920 at 30fps. Render only the shots that genuinely benefit from
  explanatory graphics; then import the MP4 as a scene asset in Remotion.
- Manim is CPU-intensive. GitHub-hosted Linux runners are the preferred place to render. Avoid
  making this a required step on the user's low-spec Windows laptop.

## One-time setup (Windows PowerShell)

From the repository root:

```powershell
py -3.12 -m venv .venv-manim
.\.venv-manim\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r manim\requirements.txt
manim checkhealth
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv-manim\Scripts\Activate.ps1
```

The official Manim Windows guide recommends an isolated environment and documents optional
Visual C++ Build Tools if a dependency wheel needs compilation:
https://docs.manim.community/en/stable/installation/windows.html

## Test Manim on GitHub Actions (no local installation)

After this branch is merged, open **Actions → Optional Manim Asset Smoke Test → Run workflow**.
The workflow installs Manim only for that manual run, renders the sample and verifies that the MP4
is exactly 1080x1920 at 30fps. It uploads the sample as a seven-day artifact. This does not run
during normal scheduled Shorts publishing.

## Render the included test scene

```powershell
python scripts\render_manim_asset.py --scene manim\scenes\physics_insert.py --class-name PhysicsInsert --output build\manim\physics_insert.mp4
```

Check the resulting file:

```powershell
ffprobe -v error -show_entries stream=width,height,r_frame_rate -of default=noprint_wrappers=1 build\manim\physics_insert.mp4
```

Expected video stream: 1080x1920 and 30/1 fps. If FFmpeg is not installed locally, run the render
in GitHub Actions instead; the existing pipeline already installs FFmpeg on its Ubuntu runner.

## Use an asset in Remotion

Copy the rendered MP4 into the episode's public assets folder, then reference it as a video layer
in the relevant Remotion shot. Keep the original narration timing and captions authoritative.
Do not add Manim output to a scene automatically just because it exists: the shot brief must
explicitly request a diagram/technical insert.

## Free-tier and production guardrails

- Manim Community Edition is open source; the renderer itself does not require a paid API.
- Rendering consumes GitHub Actions minutes and CPU. Keep it opt-in and short.
- Do not install it into the root `requirements.txt`; the normal daily pipeline remains unchanged.
- Run the generated insert through the existing video-quality checks and visual review.
- Do not publish a Manim-only preview as a full episode.

## Upgrade / uninstall

Upgrade inside the activated environment:

```powershell
python -m pip install --upgrade manim
```

Remove the optional environment by deleting `.venv-manim`. This does not affect the main pipeline.
