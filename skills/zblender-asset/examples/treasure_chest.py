"""PLAN
Shape: a squat iron-bound oak chest on ball feet, its barrel lid propped ajar over a heap of gold.
Silhouette: round-backed lid tipped open, ring handles sticking out at the sides, four round feet.
Parts: plank body, velvet lining, curved lid staves and end boards, iron straps and corner irons with rivets,
brass lock plate with a crest, hasp with a ruby, ring handles, ball feet, coin heap, spilled coins, key, map tag.
Materials: oak wood, black iron, brass, gold, red velvet, ruby, parchment.
Sign of life: coins spilled on the floor, the key dropped beside them, a map tag tied on crooked.
Print: a crest on the lock plate, a map on the tag.
Budget: 15,000 triangles, texture 1024.
"""
from kit import *

NAME = "treasure_chest"
SIZE = (.89, .66, .66)
BUDGET = 15000
TEXTURE = 1024
CLOSE = [(.0, -.3, .36), (.2, -.28, .08)]
MODELS = "Assets/Props"

W, D, FOOT, TOP, RISE = .78, .46, .05, .36, .17


def build():
    oak = {a: surf(f"Chest oak wood {a}", "oak_veneer_01", "A86C3C", .55, "wood", 1.7, .55, turn=(0, 0, 0 if a == "X" else R(90))) for a in "XY"}
    iron = mat("Black iron", "3C3B42", "26252C", wear=.8)
    brass = mat("Brass", "EBC45A", "CC9A34", wear=.6)
    gold = mat("Yellow coin glaze", "FFD85A", "E9A62C", wear=.8)
    velvet = fabric("Red velvet cloth", "9A2232", "felt", 2.2, 1.6, .9)
    ruby = clear("Ruby glass", "B0142C", "5A0614", "FF5A6E")
    rnd = random.Random(5)

    def rivet(x, y, z, turn=(R(90), 0, 0), r=.009):
        return spin("Rivet iron", [(r, 0), (r * .8, r * .55), (0, r * .8)], iron, (x, y, z), 8, turn)

    # ---- body: four planks a side, small gaps between them
    step = (TOP - FOOT) / 4
    for i in range(4):
        z = FOOT + i * step
        for s in (-1, 1):
            box("Plank", (W, .03, step - .004), (0, s * (D / 2 - .015), z), oak["X"], .006)
            box("End plank", (.03, D - .06, step - .004), (s * (W / 2 - .015), 0, z), oak["Y"], .006)
    box("Floor board", (W - .05, D - .05, .02), (0, 0, FOOT), oak["X"])
    for s in (-1, 1):
        box("Lining", (W - .06, .006, TOP - FOOT - .03), (0, s * (D / 2 - .033), FOOT + .02), velvet, .002)
        box("Lining end", (.006, D - .06, TOP - FOOT - .03), (s * (W / 2 - .033), 0, FOOT + .02), velvet, .002)

    # ---- irons on the body
    for s in (-1, 1):
        box("Rim iron", (W + .012, .042, .022), (0, s * (D / 2 - .015), TOP - .018), iron, .004)
        box("End rim iron", (.042, D - .06, .022), (s * (W / 2 - .015), 0, TOP - .018), iron, .004)
        box("Foot rail iron", (W + .012, .012, .028), (0, s * (D / 2 + .001), FOOT - .002), iron, .003)
        box("End foot rail iron", (.012, D, .028), (s * (W / 2 + .001), 0, FOOT - .002), iron, .003)
        for x in (-.245, .245):
            box("Strap iron", (.05, .008, TOP - FOOT - .012), (x, s * (D / 2 + .002), FOOT), iron, .002)
            for z in (.095, .19, .285): rivet(x, s * (D / 2 + .005), z, (R(-90 * s), 0, 0))
        for t in (-1, 1):
            box("Corner iron", (.05, .01, TOP - FOOT), (s * (W / 2 - .022), t * (D / 2 + .001), FOOT), iron, .002)
            box("Corner iron side", (.01, .05, TOP - FOOT), (s * (W / 2 + .001), t * (D / 2 - .022), FOOT), iron, .002)
            for z in (.09, .19, .29):
                rivet(s * (W / 2 - .022), t * (D / 2 + .005), z, (R(-90 * t), 0, 0))
                rivet(s * (W / 2 + .005), t * (D / 2 - .022), z, (0, R(90 * s), 0))
            spin("Foot iron", [(.012, 0), (.033, .012), (.038, .028), (.028, .046), (.034, .058)], iron, (s * (W / 2 - .04), t * (D / 2 - .04), 0), 14)
        # ring handle on a boss
        x = s * (W / 2 + .004)
        spin("Boss iron", [(.028, 0), (.022, .008), (.01, .016), (0, .018)], iron, (x, 0, .27), 12, (0, R(90 * s), 0))
        pipe("Ring iron", [(x + s * (.016 + .012 * (1 - math.sin(a))), .055 * math.cos(a), .215 + .055 * math.sin(a)) for a in [i / 20 * math.tau for i in range(20)]], .0095, iron, closed=True)

    # ---- lock: brass plate with a crest
    front = -D / 2
    box("Lock plate brass", (.12, .012, .13), (0, front - .006, .2), pic("crest", made="brass"), .003)
    for x in (-.048, .048):
        for z in (.212, .318): spin("Screw brass", [(.007, 0), (.005, .004), (0, .005)], brass, (x, front - .012, z), 8, (R(90), 0, 0))

    # ---- gold inside
    blob("Gold heap", [((x, y, z), (rx, ry, rz)) for x, y, z, rx, ry, rz in ((-.19, 0, .28, .17, .16, .07), (.03, -.02, .30, .19, .17, .085), (.21, .02, .285, .15, .16, .07), (0, .02, .25, .34, .18, .07))], mat("Heap coin glaze", "DC9A24", "A8680F", wear=.8), .02, smooth=3, thin=.12)
    coin_m = [gold, gold, mat("Pale coin glaze", "FFE891", "E8B94A", wear=.8)]
    def coin(at, tilt, k=0):
        spin("Coin", [(0, 0), (.027, 0), (.029, .008), (.018, .006), (0, .006)], coin_m[k % 3], at, 10, (tilt[0], tilt[1], 0))
    for i in range(72):
        x, y = rnd.uniform(-.33, .33), rnd.uniform(-.185, .13)
        z = .393 - .05 * (x / .34) ** 2 - .9 * (y + .02) ** 2 + rnd.uniform(-.012, .016)
        coin((x, y, z), (rnd.uniform(-.45, .45), rnd.uniform(-.45, .45)), i)
    for x, y, s in ((.12, -.08, 1), (-.21, -.05, .75)):
        spin("Gem setting brass", [(.03 * s, 0), (.038 * s, .01), (.03 * s, .014)], brass, (x, y, .37), 8, (R(20), R(-15), 0))
        spin("Ruby glass", [(0, 0), (.03 * s, .016 * s), (.018 * s, .032 * s), (0, .036 * s)], ruby if s == 1 else clear("Emerald glass", "128A55", "06502E", "6AF0B0"), (x, y, .374), 8, (R(20), R(-15), 0))

    # ---- the lid: built closed, then tipped back about its hinge
    lid = []
    def curve(a, grow=0.0):
        return (-(D / 2 + grow) * math.cos(a), TOP + .006 + (RISE + grow) * math.sin(a))
    def band(name, x, wide, a0, a1, thick, m, grow=0.0, n=4):
        def fn(u, v):
            y, z = curve(a0 + (a1 - a0) * v, grow); return (x + (u - .5) * wide, y, z)
        lid.append(sheet(name, fn, 1, n, thick, m, subdiv=0))
    for i in range(7):
        band("Stave", 0, W - .02, i * math.pi / 7 + .012, (i + 1) * math.pi / 7 - .012, .028, oak["X"], -.012, 3)
    for s in (-1, 1):
        outline = [(-D / 2 + .012, TOP + .006)] + [curve(i / 12 * math.pi, -.012) for i in range(1, 12)] + [(D / 2 - .012, TOP + .006)]
        lid.append(plate("Lid end", outline, .03, oak["Y"], (s * (W / 2 - .025), 0, 0), (0, 0, R(90)), .005))
        band("Lid edge iron", s * (W / 2 - .022), .05, 0, math.pi, .012, iron, .008, 14)
        band("Lid strap iron", s * .245, .05, 0, math.pi, .01, iron, .006, 14)
        for x in (s * (W / 2 - .022), s * .245):
            for a in (.28, .9, 1.57, 2.25):
                y, z = curve(a, .011)
                lid.append(rivet(x, y, z, (math.atan2(math.cos(a) / (D / 2), math.sin(a) / RISE), 0, 0)))
        lid.append(box("Lid rim iron", (W + .012, .026, .026), (0, s * (D / 2 - .008), TOP + .002), iron, .004))
    lid.append(box("Lid lining", (W - .07, D - .07, .006), (0, 0, TOP + .01), velvet, .002))
    lid.append(box("Hasp brass", (.052, .012, .085), (0, front - .012, TOP - .048), brass, .004))
    lid.append(spin("Hasp setting", [(.027, 0), (.027, .006), (.019, .01)], brass, (0, front - .016, TOP - .012), 16, (R(90), 0, 0)))
    lid.append(spin("Hasp ruby glass", [(.018, 0), (.015, .008), (0, .014)], ruby, (0, front - .025, TOP - .012), 8, (R(90), 0, 0)))
    bpy.context.view_layer.update()
    hinge = Matrix.Translation((0, D / 2, TOP))
    tip = hinge @ Matrix.Rotation(R(-24), 4, 'X') @ hinge.inverted()
    for o in lid: o.matrix_world = tip @ o.matrix_world

    # ---- spilled coins, the key and the map tag
    for i, (x, y) in enumerate(((-.3, -.3), (-.25, -.33), (-.215, -.285), (-.34, -.34), (-.13, -.32), (.3, -.32), (.34, -.29), (-.285, -.31))):
        coin((x, y, .008 if i == 7 else 0), (R(14), R(-10)) if i == 7 else (0, 0), i)
    pipe("Key brass", [(.07, -.315, .009), (.2, -.345, .009)], .0075, brass)
    pipe("Key bow brass", [(.045 + .028 * math.cos(i / 14 * math.tau), -.309 + .028 * math.sin(i / 14 * math.tau), .009) for i in range(14)], .0075, brass, closed=True)
    for k in (.82, .97):
        x, y = .07 + .13 * k, -.315 - .03 * k
        pipe("Key tooth brass", [(x, y, .009), (x - .007, y - .03, .009)], .006, brass)
    pipe("Tag leather cord", [(W / 2 - .02, -.05, TOP - .01), (W / 2 + .012, -.14, .29), (.335, front - .012, .265), (.33, front - .016, .24)], .0028, mat("Leather cord", "6A3B22"), bend=.03, sides=5)
    box("Map tag paper", (.085, .002, .11), (.325, front - .018, .13), pic("map"), 0, (0, R(9), 0))
