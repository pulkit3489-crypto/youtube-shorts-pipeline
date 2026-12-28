# Vendored Remotion production skills

These reference-only agent skills were copied from [Gang-of-Beads/remotion-killer-skill](https://github.com/Gang-of-Beads/remotion-killer-skill) at the time of integration.

Included:
- remotion-3d: deterministic Three.js / React Three Fiber scenes, camera, materials, lighting and particles.
- remotion-audio-sync: narration timing, music sync, captions and mixing.
- remotion-video-qa: render evidence, visual/audio checks and acceptance criteria.
- remotion-rendering: render settings, WebGL CI constraints and performance budgeting.

License: MIT. The upstream license is included in this directory. Copyright remains with the upstream authors.

Project-specific guardrails:
- Keep the current Remotion + Three.js pipeline; do not add Blender or a new rendering service.
- Do not add runtime network downloads, paid APIs, remote HDRIs or new paid dependencies.
- Keep all animation deterministic from Remotion time/frame values.
- Use existing Edge TTS unless a provider is explicitly confirmed as free for this account.
- Preserve the existing publishing schedule and all long-form schedule definitions.
- Use these files as engineering guidance, not as permission to copy another creator's content.
