# Short video quality gate

## Release flow

A scheduled run must complete the following stages in order:

1. Generate the episode and per-shot asset plan.
2. Render the complete Remotion composition.
3. Run technical media checks (video stream, audio stream, 1080x1920, 30fps, plausible duration, non-silent/non-clipping audio).
4. Sample nine frames across the finished MP4 and run the Gemini visual audit against the episode brief.
5. Upload only if both technical and visual checks pass.

Any missing API key, exhausted Gemini quota, malformed audit response, technical failure, or visual rejection stops the run before the YouTube uploader. The failure artifact includes the episode data and visual QA report (or an explicit failed-report marker).

## Visual rubric

| Category | Minimum |
|---|---:|
| Character identity, outfit and dimensional appearance | 7/10 |
| Background depth and story relevance | 7/10 |
| Framing and readable action | 7/10 |
| Match between shot brief and rendered scene | 7/10 |
| Caption readability and safe placement | 7/10 |
| Lighting, materials and visual polish | 7/10 |
| Overall | 8/10 |

Hard failures include blank/placeholder backgrounds, unrelated random text boards, severely cropped or tiny hero characters, obvious flat-cardboard character rendering, inconsistent hero identity, and major mismatch between narration/shot brief and visible scene.

## Public publishing protection

The daily workflow defaults to **unlisted** uploads. This preserves automatic generation, rendering, and delivery to the channel without exposing a render publicly before it has been reviewed.

To re-enable public scheduled publishing after inspecting several complete videos and their QA reports, the repository owner can add this GitHub Actions repository variable:

- Name: `ALLOW_AUTO_PUBLICATION`
- Value: `true`

If the variable is absent or not exactly `true`, a requested `public` privacy setting is downgraded to `unlisted`. This is an intentional safety default, not a pipeline error.

## What the automated visual check cannot prove

A nine-frame contact sheet cannot reliably detect temporal defects such as frozen characters, poor lip/audio sync, flicker, jitter, unnatural motion, or continuity errors between sampled frames. The report explicitly records that motion still needs review. Do not treat a passing AI score as a guarantee of a production-ready video.

## Agnes and other creative repositories

Agnes remains an isolated experiment until a live generation has been made with an owner-provided API key and the output passes identity, motion, portrait-orientation, story-match, and visual-quality review. It is not called by the daily schedule and does not replace Remotion.

Blender MCP is not included. Hallmark is a website design tool rather than a video renderer. Anything2Explainer has a non-commercial license restriction in the reviewed version. Lemo Opuscar and Huashu Motion are separate creative toolchains and are not runtime dependencies of this pipeline. ECC is optional developer tooling, not a video-generation engine or a production dependency.
