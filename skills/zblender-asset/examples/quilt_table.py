"""PLAN
Shape: a low table whose thick patchwork quilt pours from under a wooden top and spreads in soft folds on the floor.
Silhouette: thin overhanging slab, fat flaring skirt with a wavy hem, a mound of mandarins on top.
Parts: oak top, under-frame, 4 legs, warm inside, puffy quilt, cream lining, turned-back corner, hem binding,
  sewn tag, woven basket, mandarins with stems and leaves, opened peel with segments, mug of cocoa on a cork coaster,
  book left face down, heater cord with its switch.
Materials: oak, quilted printed cotton, fleece, bamboo, mandarin skin, glaze, cork, paper, plastic.
Sign of life: one corner turned back (come and sit), a half eaten mandarin, a book face down, cocoa, a mug ring.
Keep: the name, 1.3 x 1.0 m, table top at z .38 (the game stands a tea tray there, x +-.2, y -.30..0: keep clear),
  pink/coral quilt, light wood, mint, mandarins.
"""
from kit import *
NAME = "quilt_table"
SIZE = (1.30, 1.00, .53)
BUDGET = 16000
TEXTURE = 2048
CLOSE = [(-.45, -.40, .18), (.20, .02, .40)]

NC, NR = 28, 4                      # patchwork squares, the same grid as quilt.png
AX, BY, RC = .50, .36, .09          # the top's half sizes and corner
LS, LA = (AX - RC) * 2, (BY - RC) * 2
QA = math.pi / 2 * RC
PER = 2 * LS + 2 * LA + 4 * QA


def edge(l):
    """Point and outward direction l metres round the rounded rectangle, starting front middle, going right."""
    l = (l + LS / 2) % PER
    for i, (n, length) in enumerate((((0, -1), LS), ((1, 0), LA), ((0, 1), LS), ((-1, 0), LA))):
        n = Vector((n[0], n[1], 0)); t = Vector((-n.y, n.x, 0))
        half = Vector((n.x * AX, n.y * BY, 0))
        if l <= length: return half + t * (l - length / 2), n
        l -= length
        if l <= QA:
            a = l / RC; c = half + t * (length / 2) - n * RC
            d = n * math.cos(a) + t * math.sin(a)
            return c + d * RC, d
        l -= QA
    return Vector((0, -BY, 0)), Vector((0, -1, 0))


PROFILE = [(-.035, .347), (.012, .338), (.052, .288), (.072, .175), (.082, .072), (.098, .024), (.132, .008)]
def _cr(p0, p1, p2, p3, t): return tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3))
_P = [PROFILE[0]] + PROFILE + [PROFILE[-1]]
_fine = [_cr(*_P[i:i + 4], k / 12) for i in range(len(PROFILE) - 1) for k in range(12)] + [PROFILE[-1]]
_run = [0]
for a, b in zip(_fine, _fine[1:]): _run.append(_run[-1] + math.dist(a, b))


def prof(s):
    d = s * _run[-1]
    for i in range(1, len(_fine)):
        if d <= _run[i] or i == len(_fine) - 1:
            a, b = _fine[i - 1], _fine[i]; f = (d - _run[i - 1]) / max(1e-9, _run[i] - _run[i - 1])
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), (b[0] - a[0], b[1] - a[1])


def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


FLAP = -(LS / 2 + QA / 2)           # the front left corner
def window(l):
    d = (l - FLAP + PER / 2) % PER - PER / 2
    return math.cos(d / .27 * math.pi / 2) ** 2 if abs(d) < .27 else 0


def smax(l): return 1 - .50 * window(l) ** .8


def quilt(l, s, lift=0.0):
    p, n = edge(l); (o, z), (to, tz) = prof(s); w = l / PER * math.tau
    fold = .62 * math.sin(w * 17 + 1.3) + .38 * math.sin(w * 29 + .4)
    o += .021 * fold * smooth(.15, .95, s)
    z += .012 * max(0, fold) * smooth(.7, .95, s)
    k = math.hypot(to, tz) or 1; no, nz = -tz / k, to / k          # out of the cloth, in the (out, up) plane
    if no < 0 and nz < 0: no, nz = -no, -nz
    puff = abs(math.sin(math.pi * l / PER * NC) * math.sin(math.pi * s * NR)) ** .45 * .015 * smooth(0, .12, s)
    r = puff + lift
    return p + n * (o + no * r) + Vector((0, 0, max(.005, z + nz * r)))


def surface(name, fn, nu, nv, m, closed=False, uv=None, flipped=False):
    """fn(i, j) -> point. Faces look outwards when i goes anticlockwise (seen from above) and j goes down the outside."""
    cols = nu if closed else nu + 1
    pts = [fn(i, j) for j in range(nv + 1) for i in range(cols)]
    faces, uvs = [], []
    for j in range(nv):
        for i in range(nu):
            a, b = j * cols + i, j * cols + (i + 1) % cols
            q = [a, a + cols, b + cols, b]; c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            if flipped: q, c = q[::-1], c[::-1]
            faces.append(q); uvs.append(c)
    d = bpy.data.meshes.new(name); d.from_pydata(pts, [], faces)
    layer = d.uv_layers.new(name="Src")
    for f, c in zip(d.polygons, uvs):
        for k, li in enumerate(f.loop_indices): layer.data[li].uv = uv(*c[k]) if uv else (c[k][0] / nu, c[k][1] / nv)
    d.update(); d.polygons.foreach_set("use_smooth", [True] * len(d.polygons))
    return L.put(name, d, m)


def build():
    oak = mat("Oak wood frame", "A96C3B", "8A5329", 'wood')
    fleece = fabric("Fleece lining", "F7EBD3", "fleece", .7, 1, .25)
    bind = fabric("Binding cloth", "A8344A", "weave", .5, 1, .2)

    # table
    tub("Oak top", [(.978, .698, .07, .345), (.996, .716, .08, .349), (1.0, .72, .082, .356), (1.0, .72, .082, .372), (.996, .716, .08, .377), (.984, .704, .075, .380)], pic("top", "XY", made="wood"), bevel=0)
    box("Under frame", (.90, .62, .03), (0, 0, .318), oak, .006)
    for x in (-.40, .40):
        for y in (-.27, .27):
            box("Leg", (.058, .058, .34), (x, y, 0), oak, .008)
    tub("Warm inside under the heater", [(.83, .57, .09, .002), (.83, .57, .09, .318)], mat("Heater warm cloth", "FFC27A", "FF8A3C", 'cloth', wear=0), bevel=0)

    # quilt
    nu = NC * 6; nv = NR * 5
    at = lambda i: i / nu * PER
    surface("Quilt", lambda i, j: quilt(at(i), j / nv * smax(at(i))), nu, nv, uvpic("quilt", "cloth"), closed=True,
            uv=lambda i, j: (i / nu, 1 - j / nv * smax(at(i))))
    # lining and turned back corner
    a, b = FLAP - .27, FLAP + .27; n = 24
    lw = lambda i: a + (b - a) * i / n
    surface("Lining", lambda i, j: quilt(lw(i), j / 10 * smax(lw(i)), -.006), n, 10, fleece, flipped=True)
    fold_top = lambda l: smax(l) - .36 * window(l) ** .7
    back = lambda i, j: quilt(lw(i), fold_top(lw(i)) + (smax(lw(i)) - fold_top(lw(i))) * j / 8, .013 + .006 * math.sin(math.pi * j / 8) + .006 * math.sin(i * 1.15 + j * .5) * math.sin(math.pi * j / 8))
    surface("Turned back corner", back, n, 8, uvpic("lining", "cloth"), uv=lambda i, j: (i / n, 1 - j / 8))
    pipe("Fold edge", [quilt(lw(i), fold_top(lw(i)), .008) for i in range(n + 1)], .0075, bind, sides=6)
    pipe("Roll of the fold", [quilt(lw(i), smax(lw(i)), .007) for i in range(n + 1)], .010, fleece, sides=8)
    pipe("Hem binding", [quilt(at(i / 1.0), smax(at(i)), .001) for i in range(0, nu, 2)], .0062, bind, closed=True, sides=6)

    # sewn tag on the front hem
    tl = .17
    surface("Tag", lambda i, j: quilt(tl + i / 4 * .07, .70 + j / 3 * .13, .006), 4, 3, uvpic("tag", "cloth"), uv=lambda i, j: (i / 4, 1 - j / 3))

    # basket of mandarins
    bx, by, z = .03, .175, .38
    bamboo = mat("Bamboo wood", "D9A55C", "B37C38", 'wood', wear=.5)
    dark = mat("Bamboo wood dark", "9C6630", "7A4B20", 'wood')
    spin("Basket", [(0, 0), (.098, 0), (.128, .014), (.148, .052), (.138, .057), (.122, .024), (0, .014)], dark, (bx, by, z), 40)
    ring = lambda r, h, t: pipe("Weave", [(bx + r * math.cos(k / 36 * math.tau), by + r * math.sin(k / 36 * math.tau), z + h) for k in range(32)], t, bamboo, closed=True, sides=6)
    spin("Basket rim", [(.149 + .0085 * math.cos(k / 6 * math.tau), .055 + .0085 * math.sin(k / 6 * math.tau)) for k in range(7)], bamboo, (bx, by, z), 32)
    ring(.138, .032, .0042); ring(.120, .012, .0042)
    for k in range(24):
        c, s = math.cos(k / 24 * math.tau), math.sin(k / 24 * math.tau)
        pipe("Stave", [(bx + r * c, by + r * s, z + h) for r, h in ((.104, .003), (.132, .018), (.150, .052))], .0036, bamboo, sides=4)

    skin_o = mat("Mandarin skin paint", "F7931A", "E06C08", wear=.15)
    green = mat("Stem leaf paint", "4E7A2E", "35591F", wear=0)
    fruit = [(.0, .175, .0), (-.062, .022, .006), (.062, .028, .006), (-.006, -.058, .008), (.012, .002, .062)]
    rng = random.Random(2)
    for k, (dx, dy, dz) in enumerate(fruit):
        if k == 0: dx, dy, dz = .008, .064, .006
        px, py, pz = bx + dx, by + dy, z + .012 + dz
        o = spin("Mandarin", [(0, .004), (.018, 0), (.032, .007), (.041, .019), (.043, .032), (.039, .046), (.029, .057), (.016, .062), (.006, .061), (0, .058)], skin_o, (px, py, pz), 18, (rng.uniform(-.2, .2), rng.uniform(-.2, .2), rng.uniform(0, 6)))
        spin("Stem", [(.008, 0), (.005, .006), (0, .007)], green, (px, py, pz + .056), 7)
        if k in (4, 1): blade((px, py, pz + .061), (-1 if k == 1 else .8, -.5, .25), .052, .028, green, droop=.3, nu=2, nv=4)

    # one half eaten: the opened peel and its segments
    px, py = .34, -.12
    for k, turn in enumerate((.35, 1.85, 3.45, 4.95)):
        d = Vector((math.cos(turn), math.sin(turn), 0)); side = Vector((-d.y, d.x, 0))
        def lobe(u, v, d=d, side=side, k=k):
            wide = .072 * math.sin(math.pi * min(1, .14 + .50 * v)) ** .4 * math.sqrt(max(.08, 1 - max(0, (v - .6) / .4) ** 2))
            return Vector((px, py, .3815 + .0003 * k)) + d * .086 * v + side * wide * (u - .5) + Vector((0, 0, .022 * v ** 2.2 + .010 * (2 * u - 1) ** 2 * v))
        patch("Peel", lobe, 6, 6, skin_o, uvpic("peel", "leaf"), gap=.0022)
    flesh = mat("Mandarin flesh glaze", "FFAE3D", "F5921C", wear=0)
    def segment(cx, cy, z, turn, lean=0):
        c, s_ = math.cos(turn), math.sin(turn)
        pts = [(cx + c * u - s_ * v, cy + s_ * u + c * v, z + lean * u) for u, v in ((.012, -.027), (-.002, -.018), (-.008, 0), (-.002, .018), (.012, .027))]
        pipe("Segment", pts, .0145, flesh, taper=(.3, .85, 1, .85, .3), sides=12)
    for k in range(2): segment(px + .006 + k * .025, py - .004 + .004 * k, .400, .2 * k - .25, .2)
    segment(px - .105, py - .055, .391, 1.2)

    # cocoa on a coaster
    mx, my = -.33, -.10
    spin("Coaster", [(0, 0), (.064, 0), (.064, .006), (0, .006)], mat("Cork", "B8854F", "93653A"), (mx, my, .38), 28, bevel=.0015)
    g = glaze("Mint glaze", "8FCFBC", "4F9C8C", "D4EFE4", .09)
    spin("Mug", [(0, 0), (.033, 0), (.040, .006), (.043, .085), (.0425, .089), (.0385, .089), (.037, .084), (.035, .020), (0, .016)], g, (mx, my, .386), 32)
    pipe("Handle", [(mx - .040, my - .004, .455), (mx - .068, my - .010, .448), (mx - .070, my - .010, .420), (mx - .040, my - .004, .405)], .0075, g, bend=.012, sides=8)
    spin("Cocoa", [(0, 0), (.0372, 0), (0, .0005)], mat("Cocoa lacquer", "7A4326", "5C2F18", wear=0), (mx, my, .462), 24)
    for dx, dy, a in ((.008, .006, .3), (-.012, -.008, 1.1)):
        box("Marshmallow", (.017, .017, .013), (mx + dx, my + dy, .459), mat("Marshmallow paper", "FFF6EC", "F6E4DA", wear=0), .006, (.15, .1, a))

    # a book left face down
    bkx, bky, tilt = -.30, .18, R(17)
    page = mat("Page paper", "F4E9CF", "E2D2AE", wear=0)
    yaw = Matrix.Translation((bkx, bky, .38)) @ Matrix.Rotation(R(-22), 4, 'Z')
    for side, art in ((-1, "cover"), (1, "coverback")):
        cx, cz = side * math.cos(tilt) * .052, math.sin(tilt) * (.105 / 2) + .006
        rot = Matrix.Rotation(side * tilt, 4, 'Y')
        for name, size, up_, m in (("Pages", (.098, .140, .012), 0, page), ("Cover", (.106, .150, .0035), .0076, pic(art, "XY", made="paper"))):
            o = box(name, size, (0, 0, -size[2] / 2), m, .001)
            o.matrix_world = yaw @ Matrix.Translation(Vector((cx, 0, cz)) + rot @ Vector((0, 0, up_))) @ rot
    o = pipe("Spine", [(0, -.075, 0), (0, .075, 0)], .008, mat("Spine paper", "D2564C", "B8423C", wear=0), sides=8)
    o.matrix_world = yaw @ Matrix.Translation((0, 0, math.sin(tilt) * .105 + .012))

    # heater cord and switch at the back right corner
    cord = plastic("Cord plastic", "6B4A3A")
    cream = plastic("Switch plastic", "F0E4CC")
    pipe("Cord", [(.42, .36, .03), (.55, .45, .006), (.625, .455, .012), (.625, .41, .012)], .007, cord, bend=.035, sides=6)
    box("Switch", (.034, .072, .022), (.625, .38, .001), cream, .008)
    box("Rocker", (.018, .028, .008), (.625, .374, .020), plastic("Red plastic", "C8453F"), .003, (R(6), 0, 0))
    pipe("Cord out", [(.625, .35, .012), (.625, .30, .006), (.645, .25, .006), (.64, .20, .006)], .007, cord, bend=.025, sides=6)
