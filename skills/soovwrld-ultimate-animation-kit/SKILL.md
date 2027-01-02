---
name: soovwrld-ultimate-animation-kit
description: Make cinematic, blocky toy-style 3D story shorts in Blender with ready rigged characters, a night-harbor set, FFT ocean water, volumetric fire, spray, animated cameras, captions and sound. Use this skill whenever someone wants a Blender animation, a Roblox-style or blocky-character short, an anime-faced 3D story, a vertical video for Shorts, TikTok or Reels, giant waves, fireballs or water effects in Blender, a flat hand-drawn or ink-outlined 3D look, a "what if you were stuck there for years" story, or mentions SoovWrld, Soovierr, Ember Tide, Castaway Ink or a Miko-style animation, even if they never say "kit".
---

# SoovWrld Ultimate Animation Kit

Turn a story idea into a finished vertical short. `kit/` is a complete, working 30-second film ("Ember Tide"). You make a new film by copying it and changing what the new story needs, because the water, fire, acting and camera systems already work together.

Read [references/style-guide.md](references/style-guide.md) before planning, and look at the pictures in `references/images/`. It holds the colors, water recipe, acting rules, lens choices and quality checklist.

If the user names a style (Midnight Inkline, Clockwork Cel, Golden Insomnia, Frame Breaker, Candy Colossus, Paper Ticket Pop, Toybox Whiteout, Bloodmoon Raid, Petalfire or Runelight) or wants a different look, read its page in [references/SoovWrld-Blender-Animation-Styles.pdf](references/SoovWrld-Blender-Animation-Styles.pdf) for colors, lens, samples and signature effects. Those films' scenes and code are not in this kit: build the look in a copy of `kit/`, and tell the user what is new work.

If the user names **Castaway Ink**, asks for 3D that looks drawn (flat tones, ink outlines), or wants a "what if you were trapped in ... for ... years" story, read [references/castaway-ink.md](references/castaway-ink.md) and work from `kit/castaway_ink/` instead. That style is complete: look, rigged hero, creatures, sets, three example scenes and `starter.py` to copy. It doesn't use `set.blend`, `film.py` or `post.py`, so the rest of this page doesn't apply to it. Help the user make their own hero, place and story, not a copy of someone else's video.

## Set up

1. Copy `kit/` to a new project folder and work in the copy, so the original stays as a reference.
2. Check for Blender 5.3, Python 3.10 or newer, and `ffmpeg`. Run `pip install -r requirements.txt` from this skill's folder.
3. If you cannot run Blender here, say so. Write the code and give exact steps to run it instead of claiming a render.

`blender` below means the Blender program. On Windows it is usually `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`. Run every command inside the project folder.

## Make a film

1. **Story.** Agree on a hook, 60 to 70 spoken words, and a shot list with start frame, camera move, acting, effects and sound. Show it to the user before building.
2. **Voice (optional).** Needs the user's own ElevenLabs account; see Sound below. Time the shots to the words.
3. **Edit `film.py`** using the map below.
4. **Stills.** Render a frame or two from every shot, open them, and fix what looks wrong:
   `blender -b set.blend --python-exit-code 1 -P film.py -- stills 25 8 list 1,40,80`
5. **Lens check.** Lists objects too close to the camera. Some hits are intended foreground, so look at those frames:
   `blender -b set.blend -P near.py`
6. **Draft.** Every second frame at 33% size, then watch all of it:
   `blender -b set.blend --python-exit-code 1 -P film.py -- draft 33 10 1 686 2`
   `python post.py draft draft.mp4 2`
7. **Final.** Finished frames are skipped, so it can be stopped and restarted:
   `blender -b set.blend --python-exit-code 1 -P film.py -- final 75 28 1 686`
   `python post.py final final.mp4`
8. Go through the checklist in the style guide and tell the user what you did not check.

The arguments after `--` are: output folder, size in percent, samples, then either `START END [STEP]` or `list 1,40,80`. Because finished frames are skipped, use a new output folder (or clear the old one) after changing the code.

## What to change in `film.py`

| Part | What it controls |
| --- | --- |
| `CUT` | Shot names and start frames. The last entry, `end`, starts the title |
| `act_s`, `act_d` | Acting for Soovierr and Dad per shot: pose, position, face number, glow |
| `biped`, `cape` | Pose builders. Angles are in degrees |
| `cam_at` | Camera, target, lens, focus and shake per shot |
| `update` | Water, fire, particles, lights and visibility per frame |
| `bone`, `light`, `flame`, `sheet`, `embers`, `puffs`, `water` | Building blocks to call from `update` |

Renaming a shot means renaming it in every one of these places, since each looks shots up by name.

The film length also appears in other files. When it changes, update `686.49` in `shot`, `S.frame_end` in `setup`, the frame range in the render command, `CUTS`, the title frame (687), the caption stop time and the 720-frame loop in `post.py`, and `N`, `ST` and the effect times in `mix.py`.

Title text and gold caption words are in `post.py` (`title`, `hot`).

## Characters

`set.blend` has four rigs: `Soovierr_Rig`, `Dad_Rig`, `Pip_Rig` and `Grandma_Rig`, plus the harbor, lighthouse, boats and crowd. `film.py` animates the first two and hides the rest. Bones: `Hips`, `Chest`, `Neck`, `Head`, and `L_`/`R_` `Shoulder`, `Elbow`, `Wrist`, `Hip`, `Knee`, `Ankle`. Soovierr also has `Hair`, `Hood` and `Cape0` to `Cape4`.

Faces are cells on a painted 8 × 8 sheet, chosen by number; see the expression sheet in `references/images/`. To use a different character, add it to `set.blend` with the same bone names and point `SR` or `DR` at its rig.

## Sound

No audio is included. Without `mix2.wav`, `post.py` makes a silent video with captions from `words2.json`.

To generate sound, the user sets their own `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_ID` as environment variables. Then edit the lines in `vo.py` (and the same lines in `mix.py`) and the prompts in `sfx.py`, and run `vo.py`, `sfx.py` and `mix.py` in that order. `vo.py` and `sfx.py` spend the user's ElevenLabs credits, so ask first. Never write a key into a file.

Captions use Arial Black on Windows. Elsewhere, set `CAPTION_FONT` to any bold `.ttf` file.

## Limits worth knowing

- The film was made on one 12 GB NVIDIA card, with two render workers at most. More workers fill its memory and slow down.
- Without a supported graphics card it falls back to the processor, which is fine for small stills and very slow for a full film.
- A hidden parent object does not hide its children. Hide both.
