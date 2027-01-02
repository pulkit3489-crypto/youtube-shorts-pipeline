# SoovWrld Ultimate Animation Kit

**Turn a story idea into a cinematic, blocky toy-style 3D short in Blender, with an AI doing the work beside you.**

<p align="center">
  <a href="references/images/01-hero-and-the-wave.jpg"><img src="references/images/01-hero-and-the-wave.jpg" width="32%" alt="A small hero in a red cape faces a colossal teal wave on a harbor dock"></a>
  <a href="references/images/09-dad-still-holding.jpg"><img src="references/images/09-dad-still-holding.jpg" width="32%" alt="An armored character holds back two walls of water with glowing blue power"></a>
  <a href="references/images/08-parted-sea.jpg"><img src="references/images/08-parted-sea.jpg" width="32%" alt="The ocean split in two, seen from above, with a stony path between the water walls"></a>
</p>

[What this is](#what-this-repository-does) · [What a skill is](#what-the-skill-is) · [Gallery](#what-it-makes) · [Styles](#ten-animation-styles) · [Castaway Ink](#castaway-ink-new) · [Setup](#setup) · [Claude](#use-it-with-claude) · [ChatGPT](#use-it-with-chatgpt) · [Without an AI](#use-it-without-an-ai) · [Help](#if-something-goes-wrong)

## What this repository does

This repository holds a complete 30-second animated film, *Ember Tide*, as files you can open, render and change. Instead of starting from an empty Blender scene, you start from a film that already works and turn it into your own.

You get:

- **Characters:** four rigged characters with painted anime faces that switch expressions
- **World:** a night harbor with a lighthouse, boats and a crowd
- **Water:** open sea, a giant breaking wave and an ocean that splits in two
- **Effects:** fire, sparks, spray, mist, shock rings and bloom
- **Camera:** moving shots with shake, focus pulls and motion blur
- **Finishing:** word-by-word captions, color grade, title and a vertical 1080 × 1920 video for Shorts, TikTok and Reels
- **Style guide:** the exact colors, lenses and timing, plus a quality checklist

## What the skill is

A **skill** is a folder of instructions and files that teaches an AI how to do one job well. The AI reads [`SKILL.md`](SKILL.md) first, then opens the other files when it needs them.

With this skill, you describe a story. The AI then:

1. Writes a hook, a short narration and a shot list for you to approve
2. Changes the acting, camera, water and effects code to fit your story
3. Renders test pictures in Blender, looks at them and fixes problems
4. Renders the film and adds captions, plus sound if you set it up

The AI needs to run on your computer to use Blender. In a normal web chat it can still write the story and code, and you run the commands yourself.

## What it makes

These are finished frames from *Ember Tide*, starring the SoovWrld characters Soovierr and Dad, who are included in the kit. Click any picture to see it at 1080 × 1920.

| The wave rises | Dad holds the sea | The flame burns |
| :---: | :---: | :---: |
| <a href="references/images/01-hero-and-the-wave.jpg"><img src="references/images/01-hero-and-the-wave.jpg" width="260" alt="Hero in a red cape facing a giant wave"></a> | <a href="references/images/02-dad-holds-the-sea.jpg"><img src="references/images/02-dad-holds-the-sea.jpg" width="260" alt="Dad blocks a curling wave with a blast of blue light"></a> | <a href="references/images/03-lighthouse-flame.jpg"><img src="references/images/03-lighthouse-flame.jpg" width="260" alt="Blue flame burning on top of a lighthouse at sunset"></a> |
| *Low camera, huge scale* | *Spray, mist and a curling wave* | *Volumetric flame and sparks* |

| The decision | The gloves ignite | The fireball |
| :---: | :---: | :---: |
| <a href="references/images/04-hero-close-up.jpg"><img src="references/images/04-hero-close-up.jpg" width="260" alt="Close-up of the hero with a determined anime face"></a> | <a href="references/images/05-gloves-ignite.jpg"><img src="references/images/05-gloves-ignite.jpg" width="260" alt="Sparks fly as the hero raises both gloves"></a> | <a href="references/images/06-fireball-chase.jpg"><img src="references/images/06-fireball-chase.jpg" width="260" alt="A fireball streaks across dark water"></a> |
| *Painted expressions* | *Sparks with real motion blur* | *Chase camera over the water* |

| The ocean splits | The parted sea | Still holding on |
| :---: | :---: | :---: |
| <a href="references/images/07-ocean-splits.jpg"><img src="references/images/07-ocean-splits.jpg" width="260" alt="A burst of sparks as the ocean tears open"></a> | <a href="references/images/08-parted-sea.jpg"><img src="references/images/08-parted-sea.jpg" width="260" alt="The seabed exposed between two walls of water"></a> | <a href="references/images/09-dad-still-holding.jpg"><img src="references/images/09-dad-still-holding.jpg" width="260" alt="Dad braces on the seabed between the water walls"></a> |
| *Burst, shock ring and spray* | *Two walls of falling water* | *Power effects and rim light* |

<details>
<summary><b>Caption style and character expressions</b></summary>

<br>

<a href="references/images/10-caption-style.jpg"><img src="references/images/10-caption-style.jpg" width="260" alt="A frame with the single word night as a bold white caption"></a>

One word at a time, shown as it is spoken.

<a href="references/images/expression-sheet.jpg"><img src="references/images/expression-sheet.jpg" width="100%" alt="Numbered sheet of painted anime expressions for two characters"></a>

Each number is an expression you can pick in the code.

</details>

## Ten animation styles

The [animation styles guide (PDF)](references/SoovWrld-Blender-Animation-Styles.pdf) names the looks of ten SoovWrld films. Each page has pictures, exact colors, lens and Blender settings, and a line you can copy to ask for that look.

<a href="references/SoovWrld-Blender-Animation-Styles.pdf"><img src="references/images/animation-styles.jpg" width="100%" alt="Cover of the styles guide with one frame from each of the ten styles"></a>

| Style | Best for | The look |
| --- | --- | --- |
| **Midnight Inkline** | Racing, comedy, vehicles | Ink outlines, glossy paint, pink and cyan edge light |
| **Clockwork Cel** | Big fights and power clashes | Drawn anime effects, clock dials, teal time freeze |
| **Golden Insomnia** | Dreams, mystery, awe | Black and gold sky of blinking eyes, white floor |
| **Frame Breaker** | Fourth-wall ideas, strong hooks | Sunset city where captions and the progress bar are solid |
| **Candy Colossus** | Boss fights with heart | Tiny hero, giant cute boss, one sky color per chapter |
| **Paper Ticket Pop** | Comedy with a silly power | Sunny toy town, gold only on the power |
| **Toybox Whiteout** | Rescues, wholesome twists | Bright toy worlds that dissolve into white |
| **Bloodmoon Raid** | Epic raids and villains | Red moon, black mirror floor, game health bars |
| **Petalfire** | Emotional stories, fire powers | Cold moonlight, glowing paper flowers, body fire |
| **Runelight** | Magic systems, end of the world | Glowing rune circles, violet lightning, wire clockwork |

**What's in this repository:** the guide describes the looks. The scenes and code of these ten films aren't included, so you or your AI build a look on top of the *Ember Tide* kit. Nine of the films grew from *Ember Tide*. Midnight Inkline was made with a separate Blender setup, so it takes the most new work.

To use one, name it with your story: *"Make this in the Petalfire style."*

## Castaway Ink (new)

**3D that looks hand-drawn, with everything included.** Two flat tones, a bold ink line on the characters, one color family per scene and one thing that glows. Built for "what if you were stuck there for years" stories, and inspired by the look of Miko's "What If" films ([@MikoIf](https://www.youtube.com/@MikoIf)). All models, scenes and code are original, and Miko isn't involved.

<a href="references/castaway-ink.md"><img src="references/images/castaway-ink.jpg" width="100%" alt="Six Castaway Ink frames, the look built up in five layers, and one shot in seven color families"></a>

**What you get:** a rigged hero with 16 eyes and 15 mouths, a giant scorpion, a tentacle, a crab, four sets, seven color families, and 16 shots you can render today.

**Start here:** the [Castaway Ink guide](references/castaway-ink.md) explains the look, the story recipe and the prompts to copy.

With an AI, name the style and give it three things:

```text
/soovwrld-ultimate-animation-kit Use the Castaway Ink style.
My hero: a pizza guy
The place nobody comes back from: inside a volcano
The number: 5 years
Make one 20-second scene. Show me test pictures before you render the rest.
```

Without an AI, open a terminal in `kit/castaway_ink`:

```text
blender -b --python-exit-code 1 -P scenes.py -- stills floor_giant 78
blender -b --python-exit-code 1 -P scenes.py -- final floor_giant
python finish.py scene.mp4 render/final/floor_giant
```

To make your own, copy `starter.py`. The five things to change are marked 1 to 5.

## Setup

**Download:** click the green **Code** button above, choose **Download ZIP** and unzip it. Rename the folder from `soovwrld-ultimate-animation-kit-main` to `soovwrld-ultimate-animation-kit`.

**Install:**

1. [Blender 5.3](https://www.blender.org/download/)
2. [Python 3.10 or newer](https://www.python.org/downloads/)
3. [FFmpeg](https://ffmpeg.org/download.html)
4. The Python packages. Open a terminal in this folder and run `pip install -r requirements.txt`

A graphics card is strongly recommended. The film was made on a 12 GB NVIDIA card. AMD, Intel and Apple cards should be found automatically, but they haven't been tested.

## Use it with Claude

### Claude Code (recommended, can run Blender)

1. Put the folder in your personal skills folder:
   - Windows: `C:\Users\YOUR-NAME\.claude\skills\soovwrld-ultimate-animation-kit`
   - Mac or Linux: `~/.claude/skills/soovwrld-ultimate-animation-kit`
2. Start a new Claude Code session in the folder where you want your film.
3. Type `/soovwrld-ultimate-animation-kit` followed by your story idea, or just ask for an animation.

More: [Claude Code skills](https://code.claude.com/docs/en/skills)

### Claude chat (writes the story and code, you run Blender)

Start a chat, attach `SKILL.md`, `references/style-guide.md`, a few pictures from `references/images` and `kit/film.py`, then paste the [starter prompt](#starter-prompt). You can also install it as a skill by following [Claude's guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

## Use it with ChatGPT

### Codex (recommended, can run Blender)

Codex is OpenAI's coding agent. It comes in the ChatGPT desktop app and as a command-line tool.

1. Put the folder in your personal skills folder:
   - Windows: `C:\Users\YOUR-NAME\.agents\skills\soovwrld-ultimate-animation-kit`
   - Mac or Linux: `~/.agents/skills/soovwrld-ultimate-animation-kit`
2. Restart Codex if the skill doesn't appear.
3. In the command-line tool, type `$soovwrld-ultimate-animation-kit` followed by your story idea. You can also just ask for an animation.

More: [Codex skills](https://learn.chatgpt.com/docs/build-skills)

### ChatGPT chat (writes the story and code, you run Blender)

Start a chat, attach `SKILL.md`, `references/style-guide.md`, a few pictures from `references/images` and `kit/film.py`, then paste the [starter prompt](#starter-prompt).

On eligible Business, Enterprise, Healthcare and Edu plans, you may also be able to upload it as a skill under **Plugins → Skills → Add → Upload from your computer**. See [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).

### Starter prompt

This works in Claude and ChatGPT:

```text
Use the SoovWrld Ultimate Animation Kit. Read SKILL.md and the style guide, and look at
the reference pictures before you answer.

First give me a hook, a 30-second narration and a shot list. Wait for me to approve it.
Then change film.py to make it. If you can run Blender, render test stills, look at them
and fix what looks wrong before the full render. If you can't, give me the exact steps.

My story idea: [WRITE YOUR IDEA HERE]
```

**Example ideas**

- A kid finds a door at the bottom of the harbor, and something knocks from the other side.
- The lighthouse goes dark, and one boat is still out in the storm.
- Every night the tide brings back one thing the town lost.

## Use it without an AI

Open a terminal in the `kit` folder. If `blender` isn't found, use the full path to the Blender program.

Render three test pictures into `kit/stills`:

```text
blender -b set.blend -P film.py -- stills 25 8 list 1,176,440
```

Render a quick draft of the whole film and make a video:

```text
blender -b set.blend -P film.py -- draft 33 10 1 686 2
python post.py draft draft.mp4 2
```

The video is silent because no audio is included. [`SKILL.md`](SKILL.md) covers the full-quality render, adding sound with your own ElevenLabs account, and which parts of the code to change.

## What's inside

```text
SKILL.md                  Instructions the AI follows
references/
  style-guide.md          Colors, water, effects, camera, acting and checklist
  castaway-ink.md         How to use the Castaway Ink style, with prompts
  SoovWrld-Blender-Animation-Styles.pdf  Ten named looks with colors and settings
  images/                 1080 x 1920 frames and the expression sheet
kit/
  set.blend               Characters and world
  film.py                 The film: shots, acting, camera and effects
  water.py, fx.py, rig.py Water, effects and character helpers
  post.py                 Captions, color grade, title and video export
  near.py                 Finds objects too close to the camera
  vo.py, sfx.py, mix.py   Optional voice, sound effects and mixing
  words2.json             Caption timing
  castaway_ink/           The Castaway Ink style, works on its own
    starter.py            Copy this for your own scene
    scenes.py             Three finished scenes and a see-through host
    ink.py, hero.py       The look, the hero
    faces.py, props.py    Expressions, creatures and scenery
    finish.py             Glow, grain and video export
```

## If something goes wrong

| Problem | Try this |
| --- | --- |
| My changes don't show up | Finished frames are skipped. Use a new output folder name |
| Rendering is very slow | Look for `RENDER DEVICE` in the output. `CPU` means no supported graphics card was found |
| It runs out of graphics memory | Close other programs that use the graphics card and run only one render |
| `post.py` can't open a font | Set `CAPTION_FONT` to the path of any bold `.ttf` file |
| `blender` or `ffmpeg` isn't found | Use the program's full path, or add it to your system PATH |

## License and credit

- **Code:** [MIT License](LICENSE). Use it for anything, and keep the license notice with copies of the code.
- **Characters, world, faces, pictures and the *Ember Tide* story:** [CC BY 4.0](LICENSE-ASSETS.md). You can use, change, share and resell them, including commercially, if you credit **SoovWrld**, link to the license and say if you changed them. The SxS Scripting host in Castaway Ink is for practice only, so use your own hero in videos you publish.

Not affiliated with or endorsed by Roblox, Blender, Anthropic, OpenAI or ElevenLabs.
