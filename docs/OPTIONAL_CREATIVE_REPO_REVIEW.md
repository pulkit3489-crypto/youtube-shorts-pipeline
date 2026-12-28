# Optional creative and coding-agent tools reviewed for Wiki Kiwi

This is a compatibility review, not an instruction to replace the production renderer.

## Decision summary

| Project | What it does | Wiki Kiwi decision |
|---|---|---|
| [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) | 99 code-rendered film styles; an agent writes Canvas/WebGL scenes, narration, music and edits. | Do not import its style library into the monetized channel pipeline. The current repository README states that from v2.0 its style prompts/guides are CC BY-NC 4.0. Its code is MIT, but the creative style library is non-commercial; that is a licensing mismatch for a monetized channel. Could study general directing ideas without copying its protected style packs. |
| [Hallmark](https://github.com/Nutlope/hallmark) | A design skill with 50 themes, browser-based visual audits and page redesign workflows. | Not relevant to the Shorts render path; it is for web UI design, not video. |
| [Anything2Explainer](https://github.com/Vincentwei1021/anything2explainer) | A Remotion 4 skill that builds black-canvas explainer videos with research, narration, TTS, aligned subtitles, chapter progress and multi-agent shot components. | Technically relevant to our Remotion stack, but its own licence is PolyForm Noncommercial, so do not incorporate it into the monetized channel pipeline. Study the publicly described workflow only; do not copy code/assets. |
| [Huashu Motion](https://github.com/alchaincyf/huashu-motion) | Agent-driven motion-graphics / launch-film editor with sound and frame-directed edits; MIT licensed; Node 22+. | Worth a separate visual/UX study. It is a standalone motion-graphics system, not a drop-in Remotion plugin. Do not add its runtime or replace Remotion. |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | MCP server and Blender add-on for 3D modelling, rigging and animation. | Not selected: it requires Blender and a local 3D application, which conflicts with this project's agreed no-Blender / existing-Remotion constraint. |
| [ECC](https://github.com/affaan-m/ECC) | Coding-agent workflow system: planning, TDD, code review, verification, security checks, skills and hooks. | Compatible as optional development tooling for OpenCode/Claude Code. It is not a video generator and does not belong in the scheduled production runtime. |

## ECC: recommended limited use

ECC's OpenCode adapter is documented upstream. For an OpenCode 2.x development environment, the upstream package instructions are:

```bash
npm install ecc-universal
```

Then add the plugin to the local OpenCode config:

```json
{
  "plugin": ["ecc-universal"]
}
```

This loads the plugin hooks and tools. It does not automatically install every agent, command and skill. Keep the setup selective and use only the workflows that improve this repository:
- planning before a multi-file pipeline change;
- TDD / targeted regression tests;
- independent code review;
- verification after rendering;
- security review of GitHub Actions and secret handling.

Do not enable autonomous loops or broad auto-approval for production publishing. ECC hooks are advisory/tooling support; GitHub Actions tests and explicit quality gates remain authoritative.

The repository does not currently contain an OpenCode project config. This review therefore documents the opt-in setup rather than silently adding an npm dependency or changing anyone's local agent configuration. The ECC package and all its hooks run only in the developer's coding environment; they do not run in GitHub Actions, Remotion rendering, or YouTube publishing.

## Agnes and Remotion boundary

Agnes remains a separate one-scene image-reference pilot in PR #25. It must pass a live generation and visual review before any production wiring. Remotion remains the final compositor for narration, captions, SFX, transitions and the 1080x1920 export until a tested replacement is approved.

## References

- ECC OpenCode adapter: https://github.com/affaan-m/ECC/tree/main/.opencode
- Lemo-Opuscar licensing and usage: https://github.com/lemomo-ai/lemo-opuscar
- Huashu Motion package and license: https://github.com/alchaincyf/huashu-motion
- MCP for Blender: https://github.com/ahujasid/mcp-for-blender
