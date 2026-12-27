# Free creative toolkit for Wiki Kiwi

This guide is deliberately conservative: no paid SaaS, no new API key, no new npm/Python dependency, and no change to the YouTube publishing job. “Free software” does not mean unlimited free cloud compute or unlimited model inference.

## What stays as the production core

Keep the current Remotion + React + Three.js scene renderer. The project already has a 1080×1920, 30 fps composition, custom character animation, camera cues, lighting palettes, Edge TTS audio, captions, and scene-specific asset generation. Replacing it with a heavy AI-video stack would reduce character consistency and put the low-end laptop under more load.

Remotion's current free licence covers individuals and teams up to three people, including commercial video creation, subject to its terms. Re-check the licence if the project becomes a larger company or team:
- https://www.remotion.dev/docs/license/faq
- https://github.com/remotion-dev/remotion/blob/main/LICENSE.md

## Recommended tools and their jobs

| Tool | Cost / licence | Use in this project | Why it is better / limitation |
|---|---|---|---|
| Remotion + Three.js (already installed) | Remotion free licence for eligible individuals/small teams; Three.js MIT | Main animation, camera, lighting, captions and final compositing | Retains deterministic scenes and the same Kiggy model. No new dependency or model quota. |
| Poly Haven | CC0 assets; no account or paywall | Optional HDRIs, environment textures and selected props for new locations | Adds real lighting/reflection references and higher-quality props without subscription or attribution requirement. Download only small/medium assets and convert them to lightweight textures; do not load 8K assets into every frame. |
| Blender | GPL-3.0, free/open source | Optional offline creation of reusable low-poly props, set pieces, simple rigs and baked environment maps | A full 3D authoring tool; use it to create assets once, then render them in the existing Three.js pipeline. Not a runtime dependency and not recommended for rendering every daily episode on the low-end laptop. |
| Ollama + Qwen3-4B (optional) | Ollama MIT; Qwen3-4B Apache-2.0 | Optional local script drafts, alternate hooks, dialogue passes and rewrites | No per-token API bill or cloud quota after download. Requires local RAM/compute and can be slow; do not make it a required daily job until hardware is checked. Model licence is separate from the runner licence. |
| Fountain plain-text screenplay format | Open text format; no service account | Keep human-reviewed scripts, dialogue and scene headings in version control | Portable, diff-friendly, and no usage limits. It is a format, not an AI writer. |

Primary references:
- Poly Haven CC0 terms: https://polyhaven.com/license
- Blender official repo and GPL-3.0: https://github.com/blender/blender
- Ollama and MIT licence: https://github.com/ollama/ollama
- Qwen3-4B model card and Apache-2.0 licence: https://huggingface.co/Qwen/Qwen3-4B
- Fountain screenplay format: https://fountain.io/

## Installed Free MIT Agent Skills (`skills/`)

| Skill folder | Source repo (MIT / Apache-2.0) | Role in this pipeline |
|---|---|---|
| `skills/rea-video/` | https://github.com/JuneYaooo/rea-video (Apache-2.0) | Shot-by-shot video reverse engineering (`report.html` + `VIDEO.md`, cuts, audio stems, remake plans) |
| `skills/animated-shorts-3d/` | https://github.com/mromidev/claude-animated-shorts (MIT) | 2D illustrated characters in 3D cel-shaded worlds with Remotion + Three.js (`STYLE_BIBLE.md`) |
| `skills/motion-design/` | https://github.com/LottieFiles/motion-design-skill (MIT) | Universal motion timing, easing curves, anticipation, overshoot, and choreography |
| `skills/yt-script/` | https://github.com/Jakeschincariol/youtube-agent-skill (MIT) | Script structure and 21 scored hook formulas |
| `skills/yt-shorts/` | https://github.com/Jakeschincariol/youtube-agent-skill (MIT) | Short-form vertical pacing, cuts, and hook-to-payoff structure |
| `skills/yt-retention/` | https://github.com/Jakeschincariol/youtube-agent-skill (MIT) | Drop-off diagnosis and pacing fixes |
| `skills/yt-viral/` | https://github.com/Jakeschincariol/youtube-agent-skill (MIT) | Pattern analysis for curiosity-gap hooks and payoffs |

See `REFERENCE_VIDEO_PLAYBOOK.md` for the 9-video visual/camera/lighting/caption standard distilled from the reference contact sheet.


## Tools deliberately not added to the daily workflow

### ComfyUI / AnimateDiff
- Repositories: https://github.com/Comfy-Org/ComfyUI and https://github.com/guoyww/AnimateDiff
- They can create image/video diffusion workflows, but they are not a guaranteed free hosted rendering service. Local generation can be GPU/VRAM intensive; model weights can have separate licences.
- Keep them as optional experiments only. Do not make them a dependency for the current low-end laptop or the daily GitHub Actions workflow.

### Cloud AI writing and image APIs
The current generator already uses Gemini API when a key is configured, and it has a deterministic fallback when the API fails. Free-tier limits, eligible models, data terms and rate limits can change. Do not describe any API as unlimited or promise a fixed number of free generations. Keep generation graceful when quota is exhausted.

### MusicGen
Do not use the standard MusicGen weights for monetized YouTube output without a different rights-cleared model: the official model card lists CC-BY-NC 4.0 for the weights, which is non-commercial.
Reference: https://github.com/facebookresearch/audiocraft/blob/main/model_cards/MUSICGEN_MODEL_CARD.md

## Background and animation quality recipe

1. **Keep the hero locked.** Kiggy remains the same stylized Roblox-like character, golden spiky hair, dark-green varsity jacket with cream sleeves, white kiwi-logo T-shirt, dark trousers and green/white shoes. No leaf and no hat. NPCs must not reuse his silhouette or hero colours.
2. **Build sets in layers.** For every scene define foreground framing props, midground action area, and distant skyline/architecture. Use a different silhouette and palette per location. Leave a quiet caption-safe zone.
3. **Light for the beat.** Use a motivated key light, soft fill and subtle rim. Use a warm/cool shift for the reveal, not random colour changes. Keep facial features legible.
4. **Move the camera deliberately.** Use a slow push-in for discovery, a lateral track for movement, a low angle for scale, and a clean hold for the reveal. One clear camera idea per shot.
5. **Use detail selectively.** One hero prop, a few topic-specific set details, restrained particles/fog, and controlled depth-of-field. Avoid dense texture noise and excessive bloom.
6. **Reuse assets.** Bake or downscale downloaded CC0 textures/HDRIs; store the asset URL, author, licence and source in an asset manifest. Prefer 1K/2K maps for mobile-first vertical video.

## Scriptwriting workflow (free-first)

1. Pick a topic with one verifiable hidden mechanism or one clearly fictional rule.
2. Generate three genuinely different hooks; choose the one with the clearest visual curiosity and personal stakes.
3. Build a 5–7 beat spine: hook → odd choice/rule → mockery or obstacle → escalation → mechanism/reversal → payoff.
4. Write spoken narration to the existing 55–65 second target (about 165–195 words at the configured voice rate); remove lines that merely describe what the viewer can already see.
5. Give the authority, rival and witness distinct goals and dialogue rhythms. Avoid repeating the same rival name, setting, wager, or hook formula from recent episodes.
6. For real physics/history, maintain a source list and an honesty note separating verified facts from invented staging. Never invent a quote or statistic.
7. Convert each beat into a shot with a readable action, a camera move, a layered background, a lighting cue and an NPC reaction.
8. Read the script aloud at the configured Edge TTS rate. Tighten any sentence that sounds unnatural or overruns its shot.
9. Check the final story for hook clarity, novelty, causal logic, factual accuracy, emotional payoff, caption-safe composition and no spoken CTA.

The generator's prompt skill now includes these guardrails, so the existing Gemini call receives them without adding a second model call or increasing API usage.

## Preview/render reliability

The preview-only workflow now uses Remotion's `swangle` OpenGL backend on GitHub-hosted Linux runners. Remotion documents `swangle` as the software-rendering option for machines without a GPU; this is a better match for hosted CI than forcing the `angle` GPU backend. It may render more slowly, but it does not require a GPU. The workflow still only type-checks and renders one still frame; it never invokes the daily publishing script.

References:
- https://www.remotion.dev/docs/gl-options
- https://www.remotion.dev/docs/gpu

## Safe rollout

- This change adds documentation/prompt rules and changes only the preview renderer.
- No npm or Python packages are added.
- No API keys, credentials, schedule, narration provider, captions, upload logic or production workflow are changed.
- Review the preview artifact and the next episode output before deciding whether to add any heavy AI image/video generator.
