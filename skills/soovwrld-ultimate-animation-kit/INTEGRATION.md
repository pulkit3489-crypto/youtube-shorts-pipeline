# Integration with `youtube-shorts-pipeline`

Source: [`Soovier/soovwrld-ultimate-animation-kit`](https://github.com/Soovier/soovwrld-ultimate-animation-kit) (CC BY 4.0 for most assets — credit **SoovWrld**).

Only lightweight code and documentation (**316 KB**) are vendored here so daily GitHub Actions checkouts stay fast. The heavy binaries (`kit/set.blend` at 21 MB and `references/` images/PDF at 8.7 MB) are intentionally excluded.

## When to use this kit

- **Not for daily CPU-only GitHub Actions:** Full Blender 5.3 renders require a GPU (12 GB NVIDIA recommended). Keep the daily automated pipeline on Remotion + Three.js.
- **For flagship local GPU / Colab / RunPod renders:** Download the full upstream assets on your GPU machine:

```bash
git clone --depth=1 https://github.com/Soovier/soovwrld-ultimate-animation-kit.git /tmp/soovwrld
cp /tmp/soovwrld/kit/set.blend skills/soovwrld-ultimate-animation-kit/kit/
cp -R /tmp/soovwrld/references/images skills/soovwrld-ultimate-animation-kit/references/
```

- **Reference recipes for Remotion + Three.js:** See `references/style-guide.md` (camera moves, lens choices, FFT ocean recipe, acting rules) and `references/castaway-ink.md` (flat ink-outlined look).

## Licensing caveat

Per `LICENSE-ASSETS.md`, commercial YouTube use is allowed under **CC BY 4.0** with credit to **SoovWrld**. Do **not** publish the default `castaway_ink` SxS Scripting host/logo — swap in Kiggy or your own character (`starter.py`) first.
