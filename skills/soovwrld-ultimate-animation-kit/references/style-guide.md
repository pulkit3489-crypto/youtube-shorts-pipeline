# Style guide: Ember Tide V2

The look, numbers and shot craft behind the kit. The code that produces it is in `../kit/`.

## 1. The look in one paragraph

Chunky toy-like Roblox characters with painted anime faces, treated like a big-budget film. The world is a stormy night harbor: near-black teal water against hot orange fire and lantern light, with a purple and ember sunset strip on the horizon. Everything has weight, wet highlights, spray, mist, shallow focus and motion blur. The characters stay simple. The light, water and camera are what look expensive.

**Always:** cold world against one warm light source; huge scale behind a small hero; foreground, subject and background in every shot; real particles and volumes; one clear action per shot.

**Never:** flat daylight, pastel water, foam everywhere, glowing 2D cards as fire, static cameras, realistic human skin, more than one caption word at a time.

## 2. Format and tools

| Item | Value |
| --- | --- |
| Length and frame | 30 s, 720 frames, 24 fps, vertical 1080 × 1920 |
| 3D | Blender 5.3, Cycles on GPU (OptiX), OptiX denoiser with albedo and normal |
| Color | AgX, "Medium High Contrast", exposure about 0.15 |
| Final render | 75% scale, 28 samples, adaptive threshold 0.03, then Lanczos upscale and light sharpening |
| Motion blur | On, shutter 0.42, centered |
| Bounces | 6 total: 1 diffuse, 2 glossy, 4 transmission, 0 volume, 32 transparent |
| Code | Python and NumPy for water, particles, acting and cameras. Python, OpenCV and Pillow for captions and grade |
| Sound | ElevenLabs voice, sound effects and music, mixed in Python, encoded with FFmpeg |

1 Blender unit is about 1 Roblox stud. Heroes stand about 6 units tall. Waves are 21 to 47 units tall.

## 3. Colors

| Use | Hex |
| --- | --- |
| Water, dark to bright | `010d18` `03303f` `056b78` `1fb3ab` |
| Light coming through thin water | `04323f` `088a90` `4ff0d8` |
| Foam and droplets | `e4f4f4` `d9f3f5` |
| Sky, low to high | `ff8a4c` `c0475f` `4c2a66` `141b45` `050a20` |
| Fire sparks, hot to cool | `fff0b8` `ff5a0a` |
| Dad's power sparks | `e8ffff` `1a8cff` |
| Monster eye | `3a0d00` `d8430a` `ffab1f` `fff0a0` |
| Hero | Navy suit, red scarf and cape, orange hair, white lightning bolt |
| Dad | Navy armor, gold trim, blue headband, glowing red chest gem |

## 4. Characters and acting

- Blocky Roblox body with rounded edges, thick limbs, box hands, one-piece head. Material is clean satin plastic and cloth.
- The face is one painted 8 × 8 expression sheet: thick anime brows, big shiny eyes, a tiny nose and a small mouth. Expressions switch instantly, never slide.
- 17 to 23 bones: hips, chest, neck, head, shoulders, elbows, wrists, hips, knees and ankles, plus hair, hood and five cape bones.
- Every move has **anticipation, action, overshoot, settle**. Use the damped spring `1 - exp(-d*t) * cos(2*pi*f*t)`.
- Drive poses from the hips and chest. Lower the hips when the character braces. The head follows late.
- Nobody is ever frozen: add breathing (0.42 Hz) and, under strain, a small 6 to 7 Hz shake.
- The cape is a wave travelling down five bones, stronger with wind and after impacts.
- Change expression at the story beat, with a blink or squeeze before a big emotion.

## 5. Water

This is the most important part. Build it from real wave math, not a noise texture on a plane.

1. **Two FFT ocean tiles.** Swell: 97 units wide, wind 15, height 0.55. Chop: 23 units, wind 6, height 0.085. Both 512 × 512 and moving with time.
2. **Dense mesh near the camera.** Sea grid 560 × 560 that is tight near the lens and stretches to 150 units away.
3. **Shaped water.** The giant wave blends a steep profile into a curling one along its width. The split sea uses one cross-section with a leaning wall, a rolled lip and a falling back. Add the FFT detail along the surface normal.
4. **Water flows.** Streaks run up the face of a rising wave and fall down the walls of the split sea.
5. **Foam only where it belongs:** where waves pinch, on the lip, at the base and in wakes. Use percentiles (0.6% to 5%) of the fold value, not fixed limits.
6. **One shader:** roughness 0.055, IOR 1.34, dark body, teal glow where the water is thin, ripple bump, and lace foam from torn Voronoi cells.
7. **Break the edge.** Throw thousands of droplets and soft mist from the lip so no edge looks like a cut mesh.

## 6. Effects

- **Fire** is an emission volume shaped by 4D noise: black, deep red, orange, yellow, near white. Use the forms *flame*, *orb* and *comet*, with a small bright core inside.
- **Sparks and droplets** are point clouds with a `velocity` value, so Cycles makes true motion streaks. Use 5,000 to 26,000 droplets on big water shots and mostly tiny sizes with a few large ones.
- **Mist** is camera-facing cards with animated 4D noise. Fade a card out when it gets close to the lens.
- **Light comes from the effect.** Every flame or power blast has its own light that flickers with it.
- **Big hits** go: a held breath, one inverted ink frame, one white frame, shock rings, burst, then clear the air within about 1.5 s so the result is readable.
- **Finish** with distance fog, bloom at 0.32 to 0.6, and lens dispersion that spikes on impact.

## 7. Camera

- Lens 18 to 28 mm for scale and speed, 35 to 56 mm for faces.
- Focus is shallow: f/0.55 to f/1.6 on characters, f/8 for the huge overhead reveal.
- Every shot moves for a reason: low push-in, orbit, crane up, whip pan, chase, fly-through, dolly out.
- Tilt the horizon 2 to 13 degrees for tension. Go up to 26 degrees while flying.
- Handheld drift is always on at 0.05 to 0.12. Impact shake jumps and then fades exponentially.
- Rack focus when attention changes from one subject to another.
- Key the camera at every frame and on both sides of each cut, so motion blur never smears across a cut.

### The 12 shots of the first film

| Frame | Shot | Camera and purpose |
| --- | --- | --- |
| 1 | Hero against the wave | Low 18 to 25 mm push. Danger is clear with no sound |
| 73 | Dad holds the sea | Low side move past dock posts, slight tilt |
| 140 | Dad's flame dies | Crane up the lighthouse |
| 176 | Hero's face | 47 to 56 mm, rack focus from the tower to the face |
| 212 | Gloves ignite | Low, then a snap zoom to the eyes |
| 255 | Charging the shot | Orbit from 22 to 106 degrees, then a whip |
| 317 | Fireball chase | Behind the comet, skimming the water |
| 358 | Ocean splits | Crane up to 30 units looking down |
| 422 | Fly through | Banking dive between the water walls |
| 480 | Dad still holding | Low hero angle on the seabed |
| 542 | Dad's face | 40 to 46 mm push, warning in his eyes |
| 590 | The eye opens | Pull back to reveal the hero and the monster |

The title runs from frame 687 to 720.

## 8. Light

- One cold moon (`8cbfff` feel) from behind the water, so waves glow through.
- One cold rim light and one weak fill on the character.
- One warm source: lighthouse, lantern or fire. It should land on the face or hands.
- Keep the background darker than the hero. Lower exposure when fire fills the frame.

## 9. Story, voice and captions

- **Frame 1 must work on mute:** show who is in trouble and what is strange.
- Shape: problem, loss, decision, one huge action, emotional find, twist. End on a cliffhanger.
- Use 60 to 70 spoken words in short lines, told by the hero. Leave silence around the biggest hit.
- The narrator is expressive and energetic. **No whispering.** Settings used: `eleven_multilingual_v2`, speed 1.03, stability 0.30, similarity 0.80, style 0.55.
- **Captions:** one word at a time, exactly when it is spoken. Arial Black, 112 px, white with a thick near-black outline, centered at y 1440 of 1920, with a quick 16% pop. Key words are gold `ffd65c`; the twist word is orange `ff7828`.
- **Sound layers:** storm bed, one designed sound per action, a sub-bass thump on the biggest hits, and orchestral drums that drop out before the split. Music ducks under the voice. Final mix is -14 LUFS.

## 10. Workflow

1. Write the story and shot list. Record the voice first, then time shots to the words.
2. Put acting, camera, water and effects for each shot in `film.py`.
3. Render small stills of every shot and fix the framing.
4. Run `near.py` to find objects too close to the lens.
5. Render a 33% draft at every second frame, add sound, and watch it all.
6. Run the full render. It skips finished frames, so it can restart safely.
7. Run `post.py`, then check the finished file.

Commands are in [SKILL.md](../SKILL.md).

> **Problems already solved**
>
> - Use at most two render workers on a 12 GB graphics card. More fills its memory and becomes much slower.
> - Black frames came from the camera passing inside a lamp post. Clip closer than 0.8 units and run `near.py`.
> - Hiding a parent object does not hide its children. Hide both.
> - Clamp time to zero before using fractional powers, or cut frames can crash.
> - If water looks pastel, darken the color ramp before touching the lights.

## 11. Quality checklist

- [ ] Frame 1 is understood on mute.
- [ ] Every shot has a cold world, one warm light, and clear depth.
- [ ] Water has dark body, glowing thin edges, limited foam and broken lips.
- [ ] Fire has volume, sparks streak, and nearby objects are lit by it.
- [ ] Every action has anticipation and settle. Nobody is frozen.
- [ ] No black frames, blocked lens, floating parts or blur across cuts.
- [ ] Every caption matches the voice, one word at a time.
- [ ] The file is 720 frames, 30 seconds, 1080 × 1920, with clear sound.

## Prompt for AI video generators

Tools that make clips from text can't use the code. This gets closest, one shot at a time, with a reference picture attached:

```text
Cinematic 3D animated film shot, vertical 9:16. Chunky toy-like Roblox-style blocky
character with a painted anime face, navy suit, red scarf and flowing red cape,
orange hair. Stormy night harbor, a colossal near-black teal wave glowing where the
water is thin, wind-torn foam lip, thousands of backlit droplets, drifting mist.
Hot orange volumetric fire is the only warm light. Low 20mm lens, slow handheld
push-in, shallow depth of field, real motion blur, strong bloom, purple and ember
strip on the horizon. No text. SHOT: [ONE ACTION AND ONE CAMERA MOVE]
```

## Reference pictures

![Hero against the wave](images/01-hero-and-the-wave.jpg)
![Dad holds the sea](images/02-dad-holds-the-sea.jpg)
![Lighthouse flame](images/03-lighthouse-flame.jpg)
![Hero close-up](images/04-hero-close-up.jpg)
![Gloves ignite](images/05-gloves-ignite.jpg)
![Fireball chase](images/06-fireball-chase.jpg)
![The ocean splits](images/07-ocean-splits.jpg)
![The parted sea](images/08-parted-sea.jpg)
![Dad still holding](images/09-dad-still-holding.jpg)
![Caption style](images/10-caption-style.jpg)
![Expression sheet: Soovierr left, Dad right](images/expression-sheet.jpg)
