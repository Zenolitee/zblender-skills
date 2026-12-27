# Helpers in `kit`

`from kit import *` gives all of these, plus `bpy, bmesh, math, random, Vector, Matrix, noise` and `R` (degrees to radians). Every shape returns its Blender object, so you can still set `.location`, `.rotation_euler`, `.scale` or `.matrix_world`.

Contents: hard shapes · soft shapes · placing · materials · prints on a surface · scanned pieces · patterns worth copying

## Hard shapes

| Call | Makes |
|---|---|
| `box(name, (w, d, h), (x, y, z), mat, bevel=.004, rot=(0,0,0), seg=2)` | a box; `at` is the middle of its **underside**; rot turns it about its middle |
| `spin(name, [(r, z), ...], mat, at, steps=24, rot, bevel=0, scale=None)` | a turned shape from bottom to top: pots, wheels, posts, bottles, lids. For an open vessel go up the outside, over a 2 to 4 mm lip and down the inside. `steps` 12 for small things, 32 to 48 for large ones. A profile that ends where it began makes a ring (tyre, rim, collar); any other is closed with flat lids |
| `pipe(name, points, r, mat, bend=0, closed=False, taper=None, sides=8, at, rot)` | a tube, wire, rope, stem. `bend` rounds corners in metres. `taper` = radius factors along the length |
| `plate(name, [(x, z), ...], thick, mat, at, rot, bevel=.003, holes=())` | a flat outline seen from the front, `thick` along y, centred on `at`. Signs, brackets, silhouettes; `holes` are more outlines. It is already turned upright, so place it with `at` and `rot`; setting `matrix_world` lays it down flat |
| `tub(name, [(w, d, corner, z), ...], mat, at, rot, bevel)` | a body with rounded corners from stacked rounded rectangles: cool boxes, bins, sinks, baskets, machines, cushions. Up the outside, over the rim and down the inside makes it hollow |
| `rounded(points, r)` / `arc(c, r, a0, a1, n=12, plane='XZ')` | point lists for the calls above: corners rounded; part of a circle in degrees |
| `again(obj, at, rot, scale)` | a linked copy, for repeated parts |

A rounded rectangle outline: `rounded([(0,-h),(-w,-h),(-w,h),(w,h),(w,-h),(0,-h)], r)[:-1]` with half sizes.

## Soft shapes

| Call | Makes |
|---|---|
| `blob(name, [((x,y,z), (rx,ry,rz)), ...], mat, voxel, smooth=6, thin=None, at)` | balls melted into one skin, like clay: animals, fruit, bread, stones, cushions. Overlap the balls well. `voxel` about 1/45 of the largest size; Costs many triangles: start with `thin=.15` for a whole figure, `.3` for a small part (keeps 15 or 30 %) and look at the triangle line. A third item per ball turns it (radians) |
| `pillow(name, [(x, z), ...], thick, mat, at, rot, rings=4)` | a stuffed shape from an outline drawn round (0, 0): bows, cushions, patches, petals. Corners are rounded for you |
| `sheet(name, fn, nu, nv, thick, mat, at, rot, subdiv=1)` | a bent surface: `fn(u, v)` returns a point, u and v from 0 to 1. Cloth, awnings, paper, leaves, bags. Wrap in `up(...)` if it lies flat |
| `patch(name, fn, nu, nv, mat, back=None)` | a thin skin seen from **both** sides: leaf, petal, flag, fan, feather, paper. `fn(u, v)` gives the point. The face is the side from which `u` runs right while `v` runs up; `v` = 0 is the bottom of the picture. The far side shows the picture mirrored, so give `back` a flipped or plain one when it has writing |
| `blade(at, direction, length, wide, mat, droop, fold, back)` | a good leaf, both sides, 112 triangles (`nu=2, nv=4` makes 32) |
| `petals(at, facing, r, mat, n=5, cup, gap, turn)` | a flower, both sides, 24 triangles a petal |
| `leaf(a, direction, length, wide, mat, droop)`, `bloom(x, y, z, r, colour)`, `bunch(x, y, z, r, colours, n, rng, high)` | a leaf, a five-petal flower, a cluster of flowers over leaves. Only seen from above: for small background plants |

## Placing things on a curved surface

Never guess where a curved surface is; ask it.

```python
s = skin(body)                                   # after body has its final shape
p, n = onto(s, (.02, -1, .11), (0, 1, 0))        # thrown from the front at x .02, z .11: where it lands, and the way out
button("Eye", s, (.02, -1, .11), .012, .014, .004, mat("Glass eye", "201820"))     # low dome: width, height, how far it stands out
stitches(s, [(x, -1, z), ...], thread, closed=True)                                # thread along a path
fuzz(body, tufts=1500, length=.0014, skip=lambda p, n: p.y < -.02 and p.z > .08)   # fur outline; LAST thing done to that part
```

`direction` is the way the throw travels: `(0, 1, 0)` hits the front, `(0, 0, -1)` the top, `(1, 0, 0)` the viewer's left side.

`drop(obj, lambda p, n: n.z < -.9 and p.z < .01)` deletes faces nobody sees, such as an underside. It gives the texture room for what is seen.

## Materials

The name decides how shiny or metallic the part is, so put the substance in it. Words it knows: metal (steel, brass, chrome, iron, zip, hinge), rough (stone, concrete, paper, cardboard, cork, brick, plaster, soil), gloss (plastic, glass, enamel, paint, tile, china, lacquer, leather, vinyl, lamp). Cloth and wood are known by their kind, but a gloss word in the name wins: "Oak frame", "saddle" or "body" turns wood glossy, so call it "Oak wood". Drum skin and hide: add "paper".

| Call | Surface |
|---|---|
| `mat(name, "RRGGBB", dark=None, look='plain', axis='X', wear=.35)` | soft two-tone colour with worn edges. `look`: `plain`, `wood` (grain along `axis`), `cloth`, `chalk`, `glow` (lights up at night), `pane` (see-through glass) |
| `fabric(name, colour, kind, amount=1, scale=1, mottle=.4, low=None, high=None, shine=0)` | cloth you can tell apart: `pile` short fur, `fleece` curly or terry, `felt` matted, `weave` satin and ribbon (add `low`, `high`, `shine=.6`) |
| `surf(name, photo, tint=None, size=1, look='plain', much=1, wear=.3)` | a photographed surface `size` metres across. `tint` recolours it and keeps the pattern; `much` = pattern strength |
| `plastic(name, colour, dark=None, scuffs=.5)` | smooth moulded plastic, enamel, lacquer: clean, with a quiet fade and a few fine scratches (`scuffs=.1` on black or very dark colours). Never put a photo grain on plastic, it looks like denim |
| `glaze(name, colour, pool, thin=None, size=.3)` | fired pottery: glossy, darker where it ran down and pooled, paler where thin. `size` = height of the piece |
| `clay(name, colour)` | bare fired clay, terracotta, stoneware: matt, fine grit, faint turning rings |
| `uvpic(file, made="leaf")` | a picture that follows a `patch`, `blade` or `petals` however it bends. On your own mesh, name the uv layer `Src` |
| `clear(name, colour, low, high)` | ice, jelly, candy, thick glass: looks lit from inside but is solid |
| `wood(light, dark, axis)` `cedar(c, size)` `steel(c)` `paint(c)` `stone(c)` `concrete(c)` `cloth(c, size)` `wool(c, size)` `flat(c, dark, n="Paint")` | short forms of the above. `paint` is enamel over metal with scuffs; `cloth` is coarse sackcloth |

Photos for `surf`: bark_willow, brown_planks_05, brushed_concrete, concrete_wall_006, curly_teddy_natural, granite_wall, green_metal_rust, hessian_230, japanese_cedar_planks, knitted_fleece, mossy_rock, oak_veneer_01, polar_fleece, rough_wood, rusty_painted_metal.

Corner shade, worn edges and a slightly darker foot are added to every material when it is baked, as strong as `.work/style.json` says, so do not paint shadows yourself. `mat` with `glow` or `pane` stays a separate part and gets no texture.

## Prints

| Call | Puts a picture on |
|---|---|
| `pic(file, across="XZ", flip=False, made="paper")` | a whole flat part, as its material: labels, posters, screens, book covers. `across`: `XZ` front, `XY` lying flat **and any `plate`**, `YZ` side, `ROUND` wrapped round an upright cylinder. `made`: what it is printed on (paper, cloth, wood, plastic, enamel, steel). Use it on a thin box, `.0004` to `.001` m proud of the thing it sits on. For a label on the back of something, turn the label part itself: `rot=(0, 0, math.pi)` |
| `decal(material, file, (left, bottom, right, top), side='-Y')` | part of a curved or furry surface, over its own material: faces, patches, logos, stains. The picture needs a transparent background. Area in metres on the finished prop, not relative to the part. Later decals lie on top of earlier ones. Give that part its own material, since every object using the material gets the decal |
| `words(text, size, mat, at)` | short raised lettering in Latin letters |

## Scanned pieces (free to use, already on disk)

`scan(folder, part=None, at, rot, scale=1, tris=None, tint=None, kind="", gain=1)`: real scanned objects, thinned to `tris`. Good as a side piece, such as an apple in a bowl. Folders: bananas, binder_notebook, boulder_01, cardboard_box_01, carrot_cake, croissant, food_apple_01, food_ginger_01, food_lime_01, food_pears_asian_01, lemon, lifebuoy, office_notepads, periwinkle_plant, plastic_crate_02, potted_plant_01, potted_plant_02, potted_plant_04, stationery_supplies, strawberry_chocolate_cake, sweet_potato, tree_stump_01, wicker_basket_01, wooden_crate_01, wooden_crate_02, yellow_onion. All are in `<skill>/photos/`.

## Patterns worth copying

```python
# A pot with a real lip and an inside
spin("Pot", [(.05, 0), (.07, .004), (.09, .10), (.098, .102), (.098, .118), (.088, .118), (.08, .10), (0, .09)], mat("Terracotta", "C4714A", "9E5535"), steps=32)

# Screws at four corners
for x in (-w, w):
    for z in (low, high): spin("Screw", [(.004, 0), (.004, .0015), (0, .002)], steel(), (x, front, z), 10, (R(90), 0, 0))

# Something slightly crooked
box("Note", (.07, .0006, .07), (.05, front - .0004, .6), pic("note"), 0, (0, R(4), 0))

# Cloth that hangs: folds deepen towards the bottom
sheet("Curtain", lambda u, v: ((u - .5) * w, .012 * math.sin(u * 40) * (1 - v), h * v), 48, 8, .002, fabric("Curtain cloth", "8FB4C8", "felt"), subdiv=0)
```

## Finished recipes to learn from

In `examples/`, each with its `_art.py`. Open one only when yours is alike, and borrow a technique, not the design.

- `spring_rider.py`: a figure in glossy plastic. Painted face, a colour band all round a body, stitched saddle, coil spring.
- `ramen_bowl.py`: food in a printed glazed bowl. Broth, noodles, sliced meat, soft egg, chopped onion, sheets of seaweed.
- `taiko.py`: wood, stretched skin, tacks, ropes and joints; a cloth hung over a rail.
- `cash_register.py`: a machine with keys, screens, labels and a tiny figure.
- `quilt_table.py`: a puffy patchwork quilt draped over a frame, with a turned-back corner.
- `morning_glory.py`: a climbing plant. Lobed leaves, trumpet flowers, vines, bamboo hoops tied with cord, stamped terracotta.

A closed ring (rim, hoop) is cleaner as a `spin` ring than as a `pipe`. `pipe` stalks eat triangles: `sides=4` or 5 for anything thinner than a finger. To turn a part and then tilt it, set `rotation_mode = 'ZYX'` on it first.

## Small things that cost others a few passes

- `ROUND` prints: the middle of the picture is the front (-Y); its left and right ends meet at the back.
- `APART n parts` in the run's output: faces that lay in the same plane were moved apart by up to a few millimetres. If a thin strip floats or the size grew slightly, sink the strip a little into its neighbour instead of laying it flush.
- Long bent tubes waste texture. When the texture check complains, build the tube as several shorter `pipe` pieces that meet at the bends.
- Details on the right side show in no close-up; put the interesting side at the front or left.
