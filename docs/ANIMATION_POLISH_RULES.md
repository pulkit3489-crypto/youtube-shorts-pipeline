# Animation Polish Rules (Extracted Additions)

Only the rules that were **not** already in the pipeline, extracted from:
- [`Soovier/soovwrld-ultimate-animation-kit`](https://github.com/Soovier/soovwrld-ultimate-animation-kit) (CC BY 4.0)
- `2D-Animation-with-Claude-Guide.pdf`

## Implemented in Code
1. **Cinematic Finishing Overlay (`episodes/ep01-golf-dimples/src/Video.tsx`):**
   - Soft radial vignette framing the center action
   - Subtle drifting warm corner light leak (`screen` blend)
   - Deterministic `4%` film grain using a cached `128×128` Canvas PNG noise tile shifted every frame (`frame % 6`) to avoid expensive per-frame CPU SVG `feTurbulence` filtering
   - Brief `0.12 s` horizontal cut whip-pan flash on shot transitions
2. **Overshoot Caption Pop-In (`Video.tsx`):**
   - `back-out` cubic overshoot easing on phrase caption entrances instead of linear scaling
3. **Punchline Snap-Zoom & Micro-Shake (`episodes/ep01-golf-dimples/src/cues.ts`):**
   - Exponentially decaying micro-shake + quick FOV punch on `T.smashed` (hook), `T.trap` (mechanism), and `T.longer` (payoff)
4. **60 Hz RMS Lip-Sync Extractor (`scripts/extract_rms_curve.py`):**
   - Computes per-frame dB loudness and `open = clamp((dB + 29) / 13, 0, 1) ^ 1.2` for driving mouth openness and speaking head nod from `mix.wav`

## Reference Guidelines for Future Shots
- **Easing presets:** big moves `cubic-bezier(0.85, 0, 0.15, 1)`, snaps `cubic-bezier(0.16, 1, 0.3, 1)`, pop-ins `back-out`.
- **Pacing:** cut or shift camera framing every **1–2 seconds**; hide captions while a big text stamp is on screen.
- **SoovWrld camera safety:** run lens-proximity checks so foreground geometry never blocks faces unexpectedly (inspired by `skills/soovwrld-ultimate-animation-kit/kit/near.py`).
- **SoovWrld licensing:** if reusing Blender assets/characters from `soovwrld-ultimate-animation-kit`, credit **SoovWrld** (CC BY 4.0) and never publish the default `castaway_ink` SxS Scripting hero/logo.
