---
name: zblender-asset
description: Make a new 3D game prop, or rebuild and polish an existing one, for any game or 3D project with headless Blender, delivered as FBX with baked pictures, in a style matched to the project (stylized, realistic, toon, low poly, grim, retro). Covers shape, materials, printed labels, baking, before and after pictures, and measured checks. Use this whenever someone asks to create, model, remake, refurbish, polish, upgrade, texture or "make less low poly" any prop, furniture, food, sign, plushie, machine, plant or decoration, even if they only name the object ("we need a bus stop", "the pot looks cheap") and never say Blender. Not for people, faces, hair or clothes on characters.
---

# Blender asset

This skill works in any project, genre and engine. `<skill>` below is the folder of this file (for example `~/.claude/skills/zblender-asset`). Run the command **from the project's folder**: recipes go in `.work/recipes/` and results in `.work/assets/` there. The look is not fixed: you match it to the project in step 0.

You write one recipe file. One command turns it into a baked game model, photographs it, puts it beside the old one and measures it. The command catches technical faults; **only your eyes catch an ugly or boring prop**, so most of the quality comes from the plan you make before coding and from how honestly you judge the sheet.

The usual failure is a prop that is technically fine and still looks cheap: a few primitives in smooth plain colours. The bar is a prop a player would stop to look at from one metre away.

## 0. Match the project's style

Do this once per project; skip it when `.work/style.json` already exists and the user has not asked for another look.

1. **Look at the project:** which engine; which models, textures and screenshots it already has (open several pictures); the genre and camera distance; the palette; flat or textured, soft or hard edges, texture sizes and triangle counts.
2. **Pick the nearest preset** and tune it. If the project has no assets yet, ask what the user is making.

| Preset | Look |
|---|---|
| `stylized` | clean, slightly stylised, rich surfaces, warm worn edges, violet corner shade (the default) |
| `realistic` | quieter colour, more grain, tight bevels, neutral shade, little edge highlight |
| `toon` | saturated and smooth, fat bevels, strong edge highlight, coloured shade, no grain, no floor shade |
| `lowpoly` | flat facets, fewer segments, no grain, 512 texture, 60 % of the triangle budget |
| `grim` | dark, washed out, grimy, heavy wear and shade |
| `retro` | 256 texture with nearest filtering, fewer segments |

3. **Write `.work/style.json`:**

```json
{"preset": "toon", "saturation": 1.2, "wear": 0.8, "reference": ["Assets/Textures/crate.png", "Screenshots/town.png"]}
```

`reference` lists pictures from the project (paths from its root); they are added to every sheet labelled `YOURS:`. Every other key overrides the preset:

| Knob | Does | stylized |
|---|---|---|
| `wear` | strength of the light worn edges | 1 |
| `shade`, `shade_tint` | strength of the corner shade; its colour as `"#RRGGBB"` | 1, violet |
| `floor` | darkening towards the floor | 1 |
| `saturation`, `value` | colour strength and brightness | 1 |
| `grain` | noise, fibre, scratches and photo pattern; 0 is smooth | 1 |
| `bevel` | multiplies every bevel width | 1 |
| `detail` | multiplies segment counts; below 1 is coarser | 1 |
| `flat` | flat shading | false |
| `texture` | texture size for every prop (else the recipe's `TEXTURE`) | unset |
| `nearest` | nearest-pixel filtering on the sheet; set the same on the texture in the engine | false |
| `budget` | multiplies each recipe's `BUDGET` | 1 |

A single recipe can differ with `STYLE = {"wear": 0.3}` (plain literal). The project's palette is not a knob: use its hex colours in the recipe.

4. **Check the match on the first asset** before making more: give `reference` a picture of an existing asset, compare the two cells on the sheet (colour strength, edge softness, amount of surface detail, shading), adjust the knobs and run again. Show the user that sheet.

## 1. Look first

- **Refurbishing:** put `MODELS = "the/folder"` in the recipe, the folder that holds `<name>.fbx` (convert other formats first), with its picture as `<name>_color.png` or `<name>.png` if it has one. Start from a stub recipe (step 3, a single box is enough) and run the command: `sheet.jpg` then shows the old model, and the output prints its size and lowest point. Also find what it is for: search the project for its name. The game places it by its origin and size, so **keep the name, size, lowest point and the way it faces**. Write down what made it recognisable (its colours, its character) and keep that. If the request names a size, that wins; say so in the report. Files several metres wide may be whole buildings: if the name does not match the request, find the prop that is really meant and say so. Then list what looks cheap; that list is your job.
- **New:** pick real sizes in metres from the real object. Choose the version that fits the world, era and place of the project.

## 2. Plan on paper, before any code

Write these at the top of the recipe as a comment. It takes two minutes and decides the result.

1. **Shape in one sentence,** and the two or three things that make it recognisable as a black silhouette. Real objects have a distinctive outline: a sagging middle, a splayed foot, a handle that sticks out.
2. **Parts:** 8 to 25 of them, in three sizes. Big masses, then the parts that explain how it is built or used (hinges, feet, seams, rims, handles, straps), then small ones that reward a close look (screws, stitches, a price sticker, a chip in the paint). If a real maker would need a part to hold it together, model it.
3. **Materials:** at least four that differ at a glance, each a different *substance*, not just a different colour. "Red, blue and white plastic" is one material.
4. **A sign of life:** what shows someone uses it? Wear where hands go, a note taped on, something left on it, one thing slightly crooked. One or two are enough.
5. **Print:** what a real one would have written or drawn on it. Labels, logos, faces, patterns and dials are painted as pictures, not modelled.
6. **Budget:** triangles about 3,000 hand-size, 8,000 chair-size, 15,000 for machines and hero props, at most 20,000. Texture 1024; use 2048 when it is over 1 m, has fur, or has writing that must be read.

**If it is an animal or a figure,** the face decides everything. List what separates this animal from a teddy bear (muzzle length, ear shape and place, cheek line, tail, stance) and make those larger than life. Build body, head and limbs as one `blob` so they flow into each other; paws are one shape with grooves between the toes, not beads. Eyes sit slightly into the head, look the same way, and have one highlight each. The tail must show from the front quarter.

**If it is a plant,** draw one leaf and one petal picture (veins, a paler edge, colour running from root to tip) and use them with `blade` and `petals`. Real plants are uneven: three leaf sizes, some turned, one yellowing, blooms at different stages. Keep the dark inside of the plant hidden behind leaves. Hundreds of flowers: 4 petals with a small count each, up to 20,000 triangles in total.

## 3. Write the recipe

Put it in `.work/recipes/<name>.py`. Read `<skill>/references/helpers.md` now: it lists every ready-made shape and material with its arguments. Prefer those over raw bpy, because they follow the style and carry fixes for the bake.

```python
"""the plan from step 2"""
from kit import *
NAME = "postbox"                 # also the file name in the game
SIZE = (.45, .40, 1.35)          # width x, depth y, height z in metres, everything included
BUDGET = 9000
TEXTURE = 1024
CLOSE = [(0, -.2, 1.0), (.1, -.2, .2)]   # two points the close-up cameras look at
HANGS = False                    # True for wall and ceiling things, whose lowest point is not the floor

def build():
    ...
```

Metres, z up, **the front faces -Y** (towards the viewer), the floor is z = 0, the origin is under the middle.

Pictures go in `<name>_art.py` beside it: a plain Pillow script that receives the output folder as `sys.argv[1]` and saves PNG files there. `<skill>/references/prints.md` has a starting point and the fonts; read it when the prop has any print, face or pattern.

## 4. Run it

```bash
python <skill>/scripts/asset.py .work/recipes/<name>.py </dev/null
```

About 30 to 170 seconds. It prints `ok` or `FIX` lines and writes `.work/assets/<name>/sheet.jpg`. The pictures show the exported file, lit plainly with a slight relief from the texture; the engine's own lighting will differ. `out/` holds `<name>_color.png`, `_metallic.png` and `_roughness.png`: use those three, not `<name>.png`, whose alpha is a material code. FBX: metres, front faces -Y in Blender.

## 5. Judge the sheet

Open `sheet.jpg` with the Read tool every time. Then open `after/close0.png` and `after/quarter.png` at full size: faults hide in the small cells. Answer these in writing, naming what you see, not what you intended:

1. Cover the label: would a stranger name the object from the small "seen from afar" picture?
2. Beside the old one: is it better at once, or only different? For a new one: does it look like a product photo or a diagram?
3. Name each material you can recognise without knowing the recipe. Fewer than four, or two that look like the same clay: fix that first.
4. Is any big area empty? Break it with a seam, a panel line, a print or a part, **not with speckle**: cloth, wood and stone have grain, but plastic, enamel and glaze are smooth and should look clean.
5. Does one part hide another worth seeing from the front, or does any part float, poke through another, look too thin to be real, or end in a raw cut edge?
6. Is anything too dark to read, or so contrasty that it looks dirty or diseased?
7. Do the back and top look finished? Players walk round things.

Write down the **three worst points**, fix those, and run again. Expect two to four passes; the first is never the best you can do, and passing numbers do not mean it is finished. Stop when the three worst points left are matters of taste.

The close-up cameras look from the front left. For a detail on the back, judge `after/back.png` at full size.

**Last test before you hand over:** write your STILL WEAK list first. If a line on it says one thing looks like another ("the glaze looks like wood", "the ice looks like pebbles", "it leans towards a teddy bear"), or that a part from the plan cannot be seen, it is not a weakness to report, it is the next thing to fix. The work is delivered once and not sent back, so nobody else will fix it.

## 6. Hand over

Leave the result in `.work/assets/<name>/`. Run with `--install` only if you were told to put it into the game; it refuses while a check fails, and keeps the old model in `before/`.

Report in this form:

```
NAME: what it is
SHEET: path of the last sheet.jpg, and how many passes
NUMBERS: triangles / budget, size, any FIX line left and why
STILL WEAK: what you would improve next, honestly
SKILL GAPS: anything this skill or its helpers got wrong, left out or made slow
```

## What usually goes wrong

| You see | Because | Do |
|---|---|---|
| Everything looks like the same clay | colour changes, substance does not | give each part its own surface: `surf` photo, `fabric` kind, `steel`, `wood`, a print |
| Toy-like, soft, generic | every shape is a default box or ball with equal rounding | uneven profile with `spin`, `blob` for soft things, crisp edges on hard things (bevel 1 to 3 mm), thin lips and rims |
| A part is black, purple or missing | its faces look inwards or down | `up()` for sheets; `inside-out at` gives the spot |
| Glitter or stripes where parts meet | two faces in the same plane | sink one part 1 to 2 mm into the other |
| Texture pattern huge or invisible | wrong `size` | real scale: weave 1 to 3 cm repeat, planks .5 to 1 m, concrete 1 m |
| A tinted photo surface is too dark | tint multiplied on a dark photo | `surf(tint=...)` already corrects; for `scan` raise `gain` |
| Metal looks grey and dead | the sheet, like many games, has little to reflect | brushed or painted steel with `wear=.5`, a lighter colour than you think |
| Fringe, grass or bristles look like spikes | even spacing, sharp tips, all one length | blunt or curled ends, two or three lengths, clumps, drooping with gravity |
| Snow, ice, foam, cream look like clay | smooth lumps in one colour | a grainy or crumbly surface, a cooler tint in the hollows only, small crisp crumbs on the outline |
| A round thing shows corners on its outline | too few steps | 32 or more `steps`, 10 or more `sides`, or shorter pipe segments; save triangles on parts nobody sees |
| Label unreadable | thin strokes, small image | bold font, strokes 1/40 of the picture or thicker, 512 px or more |
| Little of the texture is used | dozens of tiny loose pieces, or a big hidden underside | merge crumbs, leaves or shavings into a few larger shapes with a grainy surface; leave out faces nobody can see |
| `unnamed` is high | material's name says nothing | put the substance in the name: "Red enamel", "Oak wood", "Rubber plastic" |
