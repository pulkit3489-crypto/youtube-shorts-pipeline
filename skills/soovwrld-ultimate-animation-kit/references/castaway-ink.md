# Castaway Ink

3D that refuses to look like 3D: two flat tones, a bold ink line on whoever matters, painted backgrounds, one color family per scene, and one thing that glows. Made for "what if you were stuck there for years" stories.

![Six frames, the five layers, and the same shot in seven color families](images/castaway-ink.jpg)

Unlike the ten looks in the PDF guide, **this one comes with everything**: the look, a rigged hero, creatures, sets, three finished scenes and a starter file to copy. It is all in [`kit/castaway_ink/`](../kit/castaway_ink). It doesn't use `set.blend` or `film.py`.

**Inspired by** the look and story shape of Miko's "What If" films ([@MikoIf on YouTube](https://www.youtube.com/@MikoIf)). Everything here was built from scratch: no footage, models, characters or text of Miko's. Not affiliated with or endorsed by Miko. Make your own hero, your own place and your own story with it, not a copy of somebody else's video.

- [Make your first scene](#make-your-first-scene)
- [Prompts to copy](#prompts-to-copy)
- [The look: five layers](#the-look-five-layers)
- [Color families](#color-families)
- [Hero, faces and acting](#hero-faces-and-acting)
- [Creatures and sets](#creatures-and-sets)
- [Camera and scale](#camera-and-scale)
- [The story recipe](#the-story-recipe)
- [Notes for the AI](#notes-for-the-ai)
- [Checklist](#checklist)

## Make your first scene

You need Blender 5.3. FFmpeg and Python are only for turning pictures into a video. Run these inside `kit/castaway_ink` (or your copy of it). On Windows, `blender` is usually `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`.

```text
blender -b --python-exit-code 1 -P scenes.py -- stills floor_giant 78          one test picture
blender -b --python-exit-code 1 -P scenes.py -- draft  floor_giant             small, every 2nd frame
blender -b --python-exit-code 1 -P scenes.py -- final  floor_giant             1920 x 1080
python finish.py scene.mp4 render/final/floor_giant                            glow, grain, video
```

| Scene | Shots | What it teaches |
| --- | --- | --- |
| The glowing floor | `floor_wide` `floor_climb` `floor_giant` `floor_catch` | One light color, stillness, a reveal behind the hero |
| Over the deep | `deep_edge` `deep_shadow` `deep_arm` | Fear before the monster: a shadow, then drips, then the thing |
| The stone | `stone_day1` `stone_day40` `stone_lift` | Years in three shots: same set, same camera, new light |
| The host | `host_talk` `host_point` `host_shrug` `host_shock` `host_cool` | A see-through presenter to lay over your video |
| Starter | `volcano` in `starter.py` | A different hero in a different place. **Copy this one** |

Pictures land in `render/<mode>/<shot>`. Finished frames are skipped, so you can stop and start again. After changing the code, delete that shot's folder first. `SIZE=1080x1920` before the command makes a vertical video, `OUT=folder` changes where it saves. (In Windows PowerShell: `$env:SIZE="1080x1920"`.)

Then open `starter.py`. The five things to change are marked 1 to 5: colors, hero, place, shot, acting.

## Prompts to copy

Your first scene, in Claude Code or Codex:

```text
/soovwrld-ultimate-animation-kit Use the Castaway Ink style.

My hero: a pizza guy
The place nobody comes back from: inside a volcano
The number: 5 years

Make one 20-second scene from the middle of that story, starting from starter.py.
Tell me the shots first. Then render test pictures and show me before you render the rest.
```

When something looks off, say what and where, with a number:

| Instead of | Say |
| --- | --- |
| "Make it better" | "The sting should land two frames faster" |
| "It looks boring" | "Make the hero half as big in the first shot" |
| "Fix the face" | "Switch to `fear` and `wobble` on the frame the claw lifts" |
| "Too dark" | "Use the `storm` colors, and only let the eyes glow" |

A whole story:

```text
Use the Castaway Ink style and its story recipe. Write a 60-second "what if" about
[NORMAL PERSON] stuck in [PLACE] for [NUMBER] years. Open on the ending. Give me the
narration and a shot list, and wait for my yes before you build anything.
```

## The look: five layers

See them one by one with `scenes.py -- stages floor_giant 78`.

1. **Shapes.** Plain and chunky. If it reads in gray clay, it works.
2. **Two tones.** Light and shadow with a hard border and nothing in between. The border wobbles a little (`brush`), and a second, slightly darker patch sits inside big shapes (`paint`), so it looks painted.
3. **Ink line.** `outline(object, thickness)` on characters, creatures and props they touch. **Never on the background.** That is what tells the eye who to watch. About .017 on the hero, .05 on something huge.
4. **One color family and haze.** `ink.palette('night')` tints every color in the scene, and distance fades into the haze color. Build in natural colors and let the palette do the rest.
5. **One thing glows.** Scorpions, a hole in the clouds, lava. Use `glow(...)` for it and for nothing else.

```python
bark = mat('bark', '5d6a86', brush=.55, scale=1.1, paint=.35)   # rough, painted
skin = mat('beast', '3a1628', rim=.9)                           # rim: a thin bright edge
fire = glow('lava', 'ff5a1c', .95)                              # pure light, no shadow
```

Rendering is Cycles with **no bounces and no denoiser**: flat colors are clean after 6 to 12 samples. `finish.py` adds a soft glow, light grain and darker corners.

## Color families

| Name | Feels like | Use it for |
| --- | --- | --- |
| `night` | Blue, still, watched | Glowing creatures, "don't move" |
| `deep` | Dark water | Shadows below you |
| `storm` | Sick green light | The monster arrives |
| `rain` | Gray and tired | Failing again |
| `sunset` | Orange, warm | Training, winning |
| `day` | Clean, plain | Day one, comedy |
| `lava` | Red heat | In `starter.py`: shows how to add your own |

Change family when the story changes, not in the middle of a scene. Each entry in `ink.PALETTES` has a `sun`, `shade`, `haze`, how `near` and `far` the haze starts and ends, and the `ink`, `rim` and `face` tints.

## Hero, faces and acting

`Hero()` is the SxS Scripting host, here to practice with. For a video you publish, make your own. New colors and a hat already make someone else:

```python
h = Hero('Pizza', hoodie='159a94', skin='f0bd94', mask='f0bd94', pants='3a3560', logo=False, sleeves=False, cap=True)
```

Add anything with `h.add('cap', verts, faces, material, 'Head')`. The bone names match the rest of the kit. Angles are degrees: x swings forward, y tips sideways, z twists. `reach(...)` puts a hand or foot on a point.

![All eyes and mouths with their names](images/castaway-ink-faces.jpg)

- **Faces snap, they never slide.** `Faces((0, 'cool', 'line'), (1.5, 'fear', 'wobble'))` switches on the exact frame.
- **A calm, slightly silly face in a serious world** is the joke and the charm. Save the scream for one moment.
- **People move on twos** (12 drawings a second, `twos(t)`), **the camera moves on ones** (24).
- **Slow, slow, slow, then two frames.** A hit is a long wind-up, one stretched frame, contact, then a shake that dies out (`jolt`, `settle`).
- **Keep someone breathing.** `still(t)` is a character standing dead still who doesn't look frozen.

## Creatures and sets

| Piece | Where |
| --- | --- |
| Scorpion with curl, claws, rear-up and strike | `props.Scorpion` |
| Tentacle that follows any curve, with suckers | `props.Tentacle` |
| Crab with an attitude | `props.Crab` |
| Jungle floor, trees, ferns, god rays, light beads | `scenes.jungle`, `props.plant`, `trunk`, `shaft`, `dots` |
| Sea with drawn light lines, sand that drops away | `scenes.deep_sea`, `seabed`, `props.surface` |
| Beach cave, palms, rocks, tally marks on the wall | `scenes.cave`, `props.palm`, `rock`, `tally` |
| Volcano | `starter.volcano_set` |

## Camera and scale

- **Small hero, huge world.** In a wide shot the hero is a third of the picture height at most, and often much less. Get close only for a face.
- **Lens 24 to 34 mm, camera low** for anything big. Straight down for water.
- **One slow move per shot**, always drifting a little (`hand`).
- **Something close, something far.** A plant or a claw near the lens, haze behind.

## The story recipe

1. **A normal person.** One job, one habit.
2. **A place nobody comes back from.**
3. **A number.** Years, days, floors. The viewer now knows how long it lasts.
4. **Open on the ending**, at the worst second. Then go back to the start.
5. **Show what is wrong before you show the monster.** A shadow, a sound, water dripping from above.
6. **Same place, new day.** To show time, repeat one shot and change only the light and the result.
7. **Something small comes back.** The crab that watched on day one is there at the end.

Copy the recipe, not somebody's video. A new title with your own person, place and number is worth more than the hundredth copy of a famous one.

## Notes for the AI

- Copy `kit/castaway_ink/` into the project and work there. Start new scenes from `starter.py`; read `scenes.py` for examples of bigger ones.
- A shot is a function with `@shot(seconds)` that builds the set once and returns `update(t)`. It must give the same picture for the same `t`, because frames are rendered out of order and restarted.
- Set the palette first, then build. Everything visible goes through `mat(...)` or `glow(...)`; other materials ignore the palette.
- Render `stills` for the first, middle and last frame of every shot, **open them**, fix, then `draft`, then ask before `final`.
- `final` uses 12 samples. `SAMPLES=6` is about twice as fast and still clean.
- On a computer without a graphics card, a 1920 x 1080 frame took about 3 to 7 seconds at 6 samples on 4 processor cores. Render on one before promising a time.
- Blender's own Python is enough for the scenes. It has no SciPy or Pillow, so don't import them there.
- `logo.ttf` is a cut-down Kanit ([Open Font License](../kit/castaway_ink/logo-font-OFL.txt)) for the letters on the hoodie.

## Checklist

- [ ] Ink line on the characters, none on the background
- [ ] One color family, and only one thing glowing
- [ ] The hero is readable as a black shape
- [ ] Wide shots have something near and something far
- [ ] Every face change is a snap, and there is at least one per shot
- [ ] The big hit has a slow wind-up and lands in two frames
- [ ] Something was wrong on screen before the monster was
- [ ] Your own hero, place, number and words
