# External asset library integration

The production art direction is a hand-painted/stylized 3D world with flat 2D toon character cards. Use style-matched packs, not arbitrary photoreal scans.

## Selected packs
- [Quaternius Stylized Nature MegaKit](https://quaternius.com/packs/stylizednaturemegakit): 116 models (trees, plants, rocks, grass); CC0. Best fit for golf courses, outdoor scenes and nature.
- [Quaternius Modular Sci-Fi MegaKit](https://quaternius.com/packs/modularscifimegakit.html): 270+ modular environment pieces; CC0. Best fit for test chambers, tunnels and technical environments.
- [Quaternius Downtown City MegaKit](https://quaternius.com/packs/downtowncitymegakit.html): 300+ city pieces; CC0. Best fit for urban locations.
- [Quaternius Fantasy Props MegaKit](https://quaternius.com/packs/fantasypropsmegakit): 200+ medieval props; CC0. Use only when the story is medieval/fantasy.
- [Poly Haven](https://polyhaven.com/): CC0 but photoreal PBR; keep to reference/background materials only where it does not clash with the toon art direction.

## Compatibility decision
- Do not vendor SCRIPT3D's full Infinigen/agent stack into scheduled Actions. Its documented setup requires a separate Python/Blender/Infinigen installation and configurable external LLM endpoints; its listed built-in categories are mostly interiors, appliances and fruit, not a direct fit for this stylized explainer pipeline.
- Do not transplant Popsikos2DAnimations' renderer: it is a pure SVG/React 2D Remotion project. Reuse its shot-grammar concept only; the existing Three.js camera resolver maps natural-language shot descriptions to authored camera rigs.
- The generator now emits a style-matched asset-library recommendation per background, character and object. If a pack is not installed locally, it uses the matching vendored Three Live domain kit or a semantic Blender model; it must never claim that a missing external model was imported.
- Free Quaternius downloads may be a subset of the complete paid Source tier. Only use files actually available locally; do not assume the full pack is present.

## Runtime behaviour
- `scripts/generate_episode.py` tells the model to select and reuse library assets before creating new geometry, and records the chosen pack, search terms and stable asset ID in the episode JSON.
- `scripts/generate_scene_assets.py` resolves the recommendation into the per-shot build plan, alongside the existing Three Live domain-kit reference.
- `episodes/ep01-golf-dimples/src/cues.ts` now maps comparison/split-screen and motivated whip-pan descriptions to different authored camera rigs; it does not claim a true split-screen compositor.
- The Blender worker still creates story-specific hero props. External pack GLBs are not auto-downloaded by CI; that would require an official stable direct download endpoint and would add large binary files to every run. The catalog is the selection contract, not a claim that every pack model is already vendored.
