# zblender skills

Two Claude Code skills that make game content with headless Blender. Claude writes a short recipe file, one command builds it, renders it and measures it, and Claude looks at the pictures and fixes what's wrong.

- **zblender-asset**: props, furniture, food, machines, plants, decorations. Gives you an FBX with color, metallic and roughness textures.
- **zblender-animation**: character animations such as idles, walks, gestures, sitting down and two-person interactions. Gives you an FBX clip on a humanoid skeleton.

I made them for my own game and then made them generic. They're a pile of recipes and scripts, so change whatever you like.

## Before and after

A grey placeholder box, replaced by the prop skill:

![Placeholder box next to the finished treasure chest](images/before_after.jpg)

An action keyed once per event with only the arms, next to the same action written with the animation skill:

![Example clips made with the animation skill](images/demo.gif)

[The same as a video](images/demo.mp4)

![Stiff animation above, finished animation below](images/anim_before_after.jpg)

## Match your game's look

Put a file at `.work/style.json` in your project:

```json
{ "preset": "toon" }
```

Claude is told to look at your project first and write this for you.

**Props:** `stylized` (default), `realistic`, `toon`, `lowpoly`, `grim`, `retro`. The same recipe in all six:

![One treasure chest in six styles](images/styles.jpg)

You can also override single settings and point it at pictures of your own assets to compare against. The list is in the skill's `SKILL.md`.

**Animations:** `natural` (default), `calm`, `cartoon`, `snappy`. They change the trunk, head, shoulders and face timing. Hands, hips and feet stay as the recipe wrote them.

![The same clip as calm, natural and cartoon](images/anim_styles.jpg)

The animation examples are tuned for `natural`. Under the other presets a few of them fail a check and need their recipe adjusted.

## Install

```bash
git clone https://github.com/Zenolitee/zblender-skills.git
cp -r zblender-skills/skills/zblender-asset zblender-skills/skills/zblender-animation ~/.claude/skills/
```

The clone is large (about 150 MB) because of the scanned models and surface photos.

Or give your AI agent this:

```text
Install the zblender skills: clone https://github.com/Zenolitee/zblender-skills and copy the two folders
in skills/ into ~/.claude/skills/. Check that Blender runs headless and that Python has Pillow.
Then look at my project (engine, art style, existing assets), write .work/style.json to match it,
make one small prop, and show me the comparison sheet before doing more.
```

Then ask for what you need: "we need a bus stop", "make her check her watch".

## You need

- Blender. Set the `BLENDER` environment variable if it isn't found.
- Python with Pillow (`pip install pillow`)
- ffmpeg, for the animation film strips

## What I haven't tested

Only Windows with Blender 5.1.1. The animation FBX files haven't been imported into Unity or any other engine from this public version, and they carry no face animation.

## Credits and licence

The scanned models and surface photos are CC0 from [Poly Haven](https://polyhaven.com); see [CREDITS.md](skills/zblender-asset/CREDITS.md). The two dolls of the animation skill were made in VRoid Studio (pixiv); their preset meshes and textures are under VRoid's terms, not MIT (see [CREDITS.md](skills/zblender-animation/CREDITS.md)). Everything else is MIT.
