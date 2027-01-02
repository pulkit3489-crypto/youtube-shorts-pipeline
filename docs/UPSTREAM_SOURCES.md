# Upstream Source Inventory

This inventory pins the upstream default-branch revisions inspected for the director-led rebuild. Update pins deliberately; do not track floating branches in production.

| Project | Inspected revision | Intended role | License evidence / adoption rule |
|---|---|---|---|
| ToonFlow | `916ce58b8b2f9a61ef77d1764949b1829d21680e` | Primary Remotion composition candidate; timeline, props, audio-sync and vertical layout patterns | MIT `LICENSE`; retain copyright and license text for copied portions |
| CharAI | `da192003129486717d59abc2bbb6d2f214c73da6` | Isolated Kiwi acting/character animation experiment | Apache-2.0 `LICENSE` plus `NOTICE`; separately inspect `LICENSE-CHARACTERS` before using any bundled character art |
| Explainer Video | `ec2b64028ac3716a5dda559dec6551c40c164ba5` | Three.js/WebGL environment, lighting, physical prop and camera experiment | MIT `LICENSE`; retain copyright and license text for copied portions |
| Stickman Video Director | `a2c66da7f8865c0f1463d2f465c48581a0039683` | Director workflow, beat/shot planning and audio/caption process reference | MIT `LICENSE`; retain copyright and license text for copied portions |
| Free Stick Man Video Skill | `e8660507960319a8c58495bde2e878cb7b71d5c9` | Rigging, manifest discipline, GSAP motion and QA techniques | No root `LICENSE` file was found in the inspected tree. Do not copy or redistribute its code until a clear license is verified; ideas and independently written compatible implementations must still be assessed carefully. |

## Important

- These are source revisions inspected, not proof that their runtimes are compatible.
- Repository size is not a reason to vendor the entire upstream repository. Exclude galleries, showcase MP4/GIF files, generated bundles, and unrelated demos from production dependencies.
- Prefer a pinned dependency or a minimal, attributed vendor subset over a full repository copy.
- Never import a bundled character or visual asset until its own license is checked. The CharAI repository has a separate character license file.
- Every selected component must pass the integration contract and proof-scene tests before becoming a required production dependency.
