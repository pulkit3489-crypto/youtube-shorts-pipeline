# Visual tool compatibility review

Reviewed against the existing Wiki Kiwi / Remotion automation.

## Decision summary

| Tool | Decision | Reason |
|---|---|---|
| Pixel FX | Not integrated | The name alone does not identify a verifiable repository or package. Do not install an unknown dependency. Supply the exact URL if this is a different project. |
| Lemo-Opuscar | Do not integrate into scheduled production | It is a separate Claude Code-directed film studio, with a local Node/Chrome/FFmpeg/Python render chain, 30–60 minute generation workflow, token use and landscape 1920x1080 defaults. It does not act as a drop-in Remotion style library or a callable low-cost API. Its code is MIT, but style guides/prompts are CC BY-NC 4.0 with a limited permission for making commercial films; do not copy its style docs into this monetized repository without following those exact terms. |
| Manim Community Edition | Integrate as optional scene-asset tool | It produces code-based explanatory animations as MP4, which can be consumed by Remotion/FFmpeg. It is useful for physics diagrams and mechanism shots, but not character acting or cinematic story backgrounds. |

## Lemo-Opuscar

Upstream: https://github.com/lemomo-ai/lemo-opuscar

The upstream project builds complete code-rendered films, not a Remotion plugin. Its own documentation calls for Claude Code, Node 20+, FFmpeg 7+, Python 3.11+, and notes a 30–60 minute production with substantial token usage. Its defaults are 1920x1080 at 24fps (some styles differ). This conflicts with the current vertical 1080x1920, 30fps, low-cost scheduled pipeline. The docs also describe a separate frame-by-frame browser renderer, audio and mixing pipeline.

The code license is MIT. The guides and style prompts are CC BY-NC 4.0, with an additional limited permission to read/follow/adapt them to make commercial films. This is not a blanket permission to republish or bundle those docs/style prompts in another commercial product. We therefore do not vendor its styles or runtime into this repository.

Use it only as a separate manual experimentation project if desired; do not make the daily automation depend on it.

References:
- https://github.com/lemomo-ai/lemo-opuscar
- https://github.com/lemomo-ai/lemo-opuscar/blob/main/TECHNIQUE.md
- https://github.com/lemomo-ai/lemo-opuscar/blob/main/LICENSE

## Manim Community Edition

Upstream: https://github.com/ManimCommunity/manim
Docs: https://docs.manim.community/en/stable/

Manim is compatible as an optional insert generator because it renders ordinary MP4 assets. This repository adds an isolated dependency file, one portrait test scene, and a wrapper command. It does not alter root requirements, daily schedule, uploader, or default render path. It must be explicitly invoked for a scene whose brief calls for a diagram or technical explanation.

The current sample is 1080x1920 at 30fps. Use GitHub-hosted Linux runners for rendering if local Windows dependencies or laptop performance become a problem. Rendering still consumes CPU and Actions minutes, so keep clips short.

## What was added

- `manim/requirements.txt`: pinned optional Manim Community Edition dependency.
- `manim/scenes/physics_insert.py`: portrait physics animation test scene.
- `scripts/render_manim_asset.py`: wrapper that renders a selected scene and copies its MP4 to the requested output.\n- `.github/workflows/manim-preview.yml`: manually triggered GitHub Actions smoke test that installs Manim, renders the sample and asserts 1080x1920 / 30fps.
- `manim/README.md`: Windows setup, render, verification and Remotion hand-off steps.

No Manim installation occurs in the normal scheduled job. No paid service is introduced. No external tool is allowed to publish directly to YouTube.

## Verification boundary

CI can validate Python syntax without installing Manim. A real render requires the optional dependency installation and an FFmpeg-enabled environment. The generated asset must be inspected and run through the existing quality checks before it is used in an episode.
