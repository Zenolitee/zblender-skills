"""A served bowl of miso ramen.

Shape: a wide navy donburi flaring from a small foot, food heaped above the rim, a fan of nori standing at the back.
Silhouette: flared bowl on a foot ring; nori fan; chopsticks sticking out both sides; spoon handle over the right rim.
Parts: bowl with lip and foot; broth; noodle nest; loose crinkled noodles; 3 chashu; 2 egg halves; narutomaki; 3 nori;
  menma sticks; corn pile; butter cube; spring onion rings; china spoon; 2 chopsticks with lacquered ends.
Substances: glazed china, oily broth, wet noodles, seared pork, egg, paper-matt nori, bamboo shoot, lacquered wood.
Life: butter just starting to melt, chopsticks laid not quite parallel, spoon left in the soup.
Print: shop name under a rising sun, red key pattern at the lip, waves at the foot; broth, meat, egg, swirl, nori.
Budget: 13,500 triangles (the old bowl used 10,600), texture 2048 for the lettering.
"""
from kit import *
NAME = "ramen_bowl"
SIZE = (.277, .275, .178)
BUDGET = 13500
TEXTURE = 2048
CLOSE = [(.0, -.04, .115), (.0, -.13, .065)]
HANGS = False

LEVEL = .101                                   # broth surface


def disc(name, rx, ry, thick, m, at, rot=(0, 0, 0), wob=lambda a: 1, n=28, dome=.0015):
    """A slice: flat underside, softly domed top, outline radius times wob(a)."""
    bm = bmesh.new()
    def ring(f, z): return [bm.verts.new((math.cos(i / n * math.tau) * rx * f * wob(i / n * math.tau), math.sin(i / n * math.tau) * ry * f * wob(i / n * math.tau), z)) for i in range(n)]
    rs = [ring(.93, 0), ring(1, thick * .3), ring(1, thick * .75), ring(.93, thick), ring(.55, thick + dome * .8)]
    top = bm.verts.new((0, 0, thick + dome))
    for a, b in zip(rs, rs[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for i in range(n): bm.faces.new((rs[-1][i], rs[-1][(i + 1) % n], top))
    return put_(name, bm, m, at, rot)


def put_(name, bm, m, at, rot):
    return L.put(name, L.mesh(name, bm), m, at, rot)


def dome_z(x, y):
    """top of the noodle nest"""
    d = math.hypot(x / .082, (y + .002) / .072)
    return LEVEL - .004 + .021 * max(0, 1 - d * d)


def build():
    rng = random.Random(8)
    china = pic("bowl", "ROUND", made="enamel")
    spin("China bowl", [(.052, .004), (.054, 0), (.064, 0), (.066, .004), (.064, .013), (.071, .017), (.082, .023), (.094, .032), (.105, .043), (.115, .055), (.123, .068), (.129, .081), (.133, .094), (.136, .108), (.1372, .1145), (.135, .1182), (.131, .119), (.127, .1175), (.1245, .112), (.118, .090), (.102, .068), (.07, .050), (0, .044)], china, steps=56)
    spin("Broth glaze", [(0, LEVEL - .012), (.1214, LEVEL - .002), (.1224, LEVEL)] + [(0, LEVEL + .0001)], pic("broth", "XY", made="enamel"), steps=48)

    # ---- noodles: a painted nest and loose strands combed over it
    nest = bmesh.new(); n = 28; rings = []
    for f in (1, .85, .6, .3):
        rings.append([nest.verts.new((math.cos(i / n * math.tau) * .082 * f, math.sin(i / n * math.tau) * .072 * f - .002, dome_z(math.cos(i / n * math.tau) * .082 * f, math.sin(i / n * math.tau) * .072 * f - .002) - .0012)) for i in range(n)])
    mid = nest.verts.new((0, -.002, dome_z(0, -.002) - .0012))
    for a, b in zip(rings, rings[1:]):
        for i in range(n): nest.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for i in range(n): nest.faces.new((rings[-1][i], rings[-1][(i + 1) % n], mid))
    put_("Noodle nest", nest, pic("nest", "XY", made="enamel"), (0, 0, 0), (0, 0, 0))
    noodle = [mat("Noodle lacquer", "FFD460", "F6B428", wear=0), mat("Pale noodle lacquer", "FFEC9C", "FFD666", wear=0)]
    turn = R(24)
    for k in range(20):
        v = -.058 + k * .0064 + rng.uniform(-.0015, .0015); half = .085 * math.sqrt(max(.05, 1 - (v / .074) ** 2)); ph = rng.uniform(0, 7)
        pts = []
        for i in range(17):
            u = -half + 2 * half * i / 16
            w = v + .0032 * math.sin(u * 250 + ph) + .010 * math.sin(u * 30 + ph * .3 + k * .12)
            x, y = u * math.cos(turn) - w * math.sin(turn), u * math.sin(turn) + w * math.cos(turn)
            end = min(1, min(i, 16 - i) / 3)
            pts.append((x, y, LEVEL - .004 + (dome_z(x, y) - LEVEL + .0045) * (.35 + .65 * end) + .0016 * math.sin(u * 150 + ph * 2) * end + (k % 3) * .0007))
        pipe("Noodle", pts, .0024, noodle[k % 2], sides=4)
    # a fold of noodles pulled up in the open middle, where the eye goes first
    for k in range(9):
        o = (k - 4) * .0062; ph = rng.uniform(0, 7); high = .024 - abs(k - 4) * .0022 + rng.uniform(-.0015, .0015)
        pts = []
        for i in range(15):
            t = i / 14; x = -.030 + .050 * t + o * .9 + .0026 * math.sin(t * 17 + ph); y = -.006 - .062 * t + o * .55 + .004 * math.sin(t * 5)
            pts.append((x, y, LEVEL - .005 + (high + .006) * math.sin(math.pi * t) ** .6 + .0012 * math.sin(t * 23 + ph)))
        pipe("Noodle", pts, .0026, noodle[(k + 1) % 2], sides=5)

    # ---- chashu, three slices of pork belly fanned along the left
    porkm = pic("chashu", "XY", made="enamel")
    wob = lambda a: 1 + .055 * math.sin(2 * a + 1) + .03 * math.sin(5 * a)
    for r_, at, spin_, face in ((.033, (-.077, .031, LEVEL + .004), 55, porkm), (.037, (-.076, -.014, LEVEL + .007), 165, pic("chashu2", "XY", made="enamel")), (.0375, (-.050, -.055, LEVEL + .0095), -35, porkm)):
        disc("Pork", r_, r_ * .95, .0095, face, at, (R(17), R(-7), R(spin_)), wob, n=32).rotation_mode = 'ZYX'   # spin first, then tilt towards the front

    # ---- egg halves, front right
    eggm = pic("egg", "XY", made="enamel")
    def egg(at, rot):
        bm = bmesh.new(); n = 24
        def ring(f, z): return [bm.verts.new((math.cos(i / n * math.tau) * .024 * f, math.sin(i / n * math.tau) * .031 * f, z)) for i in range(n)]
        rs = [ring(.45, -.017), ring(.76, -.012), ring(.95, -.005), ring(1, .001), ring(.96, .0035), ring(.55, .0045)]
        lo, hi = bm.verts.new((0, 0, -.019)), bm.verts.new((0, 0, .0048))
        for a, b in zip(rs, rs[1:]):
            for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        for i in range(n): bm.faces.new((rs[0][(i + 1) % n], rs[0][i], lo)); bm.faces.new((rs[-1][i], rs[-1][(i + 1) % n], hi))
        put_("Egg", bm, eggm, at, rot)
    egg((.034, -.073, LEVEL + .0135), (R(28), R(5), R(36)))
    egg((.069, -.046, LEVEL + .0145), (R(24), R(12), R(-8)))

    # ---- narutomaki, right back
    disc("Fish cake", .022, .022, .006, pic("naruto", "XY", made="enamel"), (.066, .043, LEVEL + .012), (R(24), R(14), 0), lambda a: 1 + .055 * math.cos(11 * a), n=44, dome=.0006)

    # ---- menma, right back: flat strips side by side
    shoot = surf_shoot = mat("Bamboo shoot wood", "C8894A", "9C5F28", 'wood', 'X', wear=.2)
    for i, (x, y, z, a) in enumerate(((.040, .056, .004, 66), (.031, .062, .003, 74), (.047, .050, .002, 56), (.037, .058, .010, 60), (.042, .054, .012, 70))):
        box("Menma", (.058, .0115, .0055), (x, y, LEVEL + z + .0065), shoot, .0018, (R(rng.uniform(-9, 9)), R(rng.uniform(-6, 10)), R(a)), seg=1)

    # ---- corn, a heap behind the middle
    corn = [mat("Corn enamel", "FFC81E", "F5A800", wear=0), mat("Pale corn enamel", "FFDC4A", "FFC018", wear=0)]
    for i in range(36):
        layer = 0 if i < 21 else 1 if i < 31 else 2
        a = rng.uniform(0, 7); q = rng.random() ** .5 * (.027, .019, .009)[layer]
        x, y = .013 + math.cos(a) * q, .045 + math.sin(a) * q * .8
        o = spin("Corn", [(0, -.0035), (.0032, -.0022), (.0043, .0012), (.0028, .0036), (0, .0042)], corn[i % 2], (x, y, dome_z(x, y) + .0024 + layer * .0052), 6, (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 3)))
        o.scale = (1.15, .9, .95); o.data.set_sharp_from_angle(angle=R(85))

    # ---- butter, on top of it all
    butter = mat("Butter enamel", "FFEC8E", "FFD95A", wear=.2)
    disc("Butter pool", .0175, .0165, .0012, mat("Melted butter enamel", "FFC93A", "F9B524", wear=0), (-.022, .028, dome_z(-.022, .028) + .0042), (R(5), R(4), R(20)), lambda a: 1 + .09 * math.sin(3 * a) + .06 * math.sin(5 * a + 2), n=24, dome=.001)
    box("Butter", (.025, .022, .012), (-.023, .030, dome_z(-.023, .030) + .0048), butter, .0035, (R(7), R(-6), R(24)))

    # ---- spring onion, chopped rings
    greens = [mat("Spring onion enamel", "5DBB3A", "3E9428", wear=0), mat("Onion heart enamel", "D9F29A", "B4DC6C", wear=0)]
    def onion(at, rot, m, r=.0058):
        bm = bmesh.new(); n = 8
        def ring(q, z): return [bm.verts.new((math.cos(i / n * math.tau) * q, math.sin(i / n * math.tau) * q, z)) for i in range(n)]
        a, b, c, d = ring(r, 0), ring(r, .0038), ring(r * .52, .0038), ring(r * .52, .0006)
        for p, q in ((a, b), (b, c), (c, d)):
            for i in range(n): bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
        L.put("Onion", L.mesh("Onion", bm), m, at, rot)
    for i in range(22):
        a = rng.uniform(0, 7); q = rng.random() ** .55
        x, y = .032 + math.cos(a) * q * .022, -.010 + math.sin(a) * q * .019
        onion((x, y, dome_z(x, y) + .0022 + (1 - q) * .007 + rng.uniform(0, .002)), (rng.uniform(-.7, .7), rng.uniform(-.7, .7), rng.uniform(0, 3)), greens[i % 3 == 0], rng.uniform(.0045, .0062))
    for x, y in ((.012, -.040), (-.034, -.022), (.046, .022)):
        onion((x, y, dome_z(x, y) + .003), (rng.uniform(-.5, .5), .3, 0), greens[0])

    # ---- nori fan against the back wall
    nori = uvpic("nori", made="paper")
    for cx, lean, spinz, top, depth, wide in ((-.045, -19, 13, .168, .064, .042), (-.008, -16, -1, .178, .071, .050), (.029, -22, -15, .166, .064, .045)):
        base = Vector((cx, depth, .090)); h = (top - .090) / math.cos(R(lean))
        M = Matrix.Translation(base) @ Matrix.Rotation(R(spinz), 4, 'Z') @ Matrix.Rotation(R(lean), 4, 'X') @ Matrix.Rotation(R((cx + .008) * 150), 4, 'Y')
        def leaf_(u, v): return M @ Vector(((u - .5) * wide, .007 * (2 * u - 1) ** 2 + .0016 * math.sin(v * 5 + u * 3), v * h + .0012 * math.sin(u * 17) * (v == 1)))
        patch("Nori", leaf_, 5, 6, nori, gap=.0007)

    # ---- china spoon resting in the soup, handle over the right rim
    ware = plastic("White china enamel", "F4F1E8", "DCE0E6", scuffs=.2)
    path = [(0, .076, .101, .006), (.10, .082, .097, .019), (.28, .095, .097, .023), (.45, .108, .103, .015), (.58, .116, .112, .0085), (.74, .126, .123, .0085), (.9, .134, .127, .0095), (1, .1395, .128, .0085)]
    def along(t):
        for a, b in zip(path, path[1:]):
            if t <= b[0]: f = (t - a[0]) / (b[0] - a[0]); return [a[k] + (b[k] - a[k]) * f for k in (1, 2, 3)]
        return list(path[-1][1:])
    def spoon(u, v):
        x, z, w = along(v); s = 2 * u - 1
        deep = .014 if v < .42 else max(.0035, .014 - (v - .42) * .065)
        return (x, .005 - (x - .09) * .2 + s * w, z + deep * abs(s) ** 2.2)
    sheet("Spoon", spoon, 8, 18, .0022, ware, subdiv=0)
    pipe("Spoon rim", [spoon(0, i / 18) for i in range(19)] + [spoon(1, i / 18) for i in range(18, -1, -1)], .0016, mat("Blue rim enamel", "2C5290", wear=0), closed=True, sides=4)

    # ---- chopsticks across the back of the rim
    stick = wood("D99A58", "A9672E", 'X'); red = mat("Red lacquer", "C22F2A", "96201F", wear=.4); gold = mat("Gold brass band", "E8B648", wear=.3)
    for y0, y1 in ((.094, .091), (.109, .113)):
        a, b = Vector((-.1374, y0, .1215)), Vector((.140, y1, .1238))
        p = lambda t: tuple(a.lerp(b, t))
        pipe("Chopstick", [p(0), p(.35), p(.66)], .0042, stick, taper=[.55, .8, .92], sides=8)
        pipe("Chopstick lacquer", [p(.66), p(1)], .0042, red, taper=[.92, 1.05], sides=8)
        for t in (.69, .72): pipe("Band", [p(t), p(t + .014)], .0045, gold, sides=8)
