# Reference-led visual engine upgrade

The production runtime remains the existing Remotion + Three.js scene system with headless Blender for story-specific hero props. This branch adopts compatible upstream ideas without transplanting incompatible renderers or adding heavy dependencies to scheduled GitHub Actions.

## Compatible external sources
- [Quaternius Stylized Nature MegaKit](https://quaternius.com/packs/stylizednaturemegakit) — CC0, stylized nature models; outdoor/fairway environments.
- [Quaternius Modular Sci-Fi MegaKit](https://quaternius.com/packs/modularscifimegakit.html) — CC0, modular sci-fi environment pieces; test chambers/tunnels.
- [Quaternius Downtown City MegaKit](https://quaternius.com/packs/downtowncitymegakit.html) — CC0 modular city pieces.
- [Quaternius Fantasy Props MegaKit](https://quaternius.com/packs/fantasypropsmegakit) — CC0 medieval props only.
- [Popsikos2DAnimations](https://github.com/olexon515/Popsikos2DAnimations) — MIT; pure SVG/React 2D Remotion project. Use its shot grammar as reference, not its 2D renderer.
- [SCRIPT3D](https://github.com/llada60/SCRIPT3D) — Apache-2.0, but its full Infinigen/agent setup is too heavy and its built-in asset categories do not fit this stylized explainer project well. Do not install the full stack in daily CI.

## Integration
- `assets/asset_library_catalog.json` contains the curated pack catalogue, style notes, licences, semantic keywords and official URLs.
- `scripts/generate_episode.py` instructs script generation to prefer reusable library assets, assign stable asset IDs and avoid generic placeholders.
- `scripts/generate_scene_assets.py` writes the selected pack recommendation into each background/character/object build-plan record, alongside the vendored Three Live domain-kit mapping.
- `episodes/ep01-golf-dimples/src/cues.ts` maps split-screen/comparison and whip-pan intent to distinct existing authored camera rigs.
- Missing or ambiguous external pack files are never represented as imported assets: the worker uses its semantic Blender builder instead. Free pack downloads may contain only subsets; full Source-tier assets are not assumed.

## Rollout guardrails
Keep the existing Remotion renderer, audio, captions, schedule and upload flow unchanged. Do not install a second renderer, paid API, Infinigen, or a huge asset archive into daily CI. A future GLB importer should be added only after actual pack files are available and a rendered episode passes visual QA.
