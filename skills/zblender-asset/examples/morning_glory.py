"""PLAN
Shape: a flared terracotta pot in a blue saucer with a tall open cage of three bamboo canes and three hoops, wrapped in a
leafy vine with big round trumpet flowers. Silhouette: cane tips above the top hoop, stacked hoops, flared pot.
Parts: saucer, pot, pot rim, soil, gravel, fertiliser pellets, three canes with nodes, three hoops, palm-cord ties, three
vines, three-lobed leaves (dark, young, one or two yellow), open flowers (blue, purple, pink, at different angles), twisted
buds with sepals, tendrils, market tag on a cord, fallen wilted bloom and yellow leaf.
Materials: matt terracotta, glazed blue ceramic, soil, bamboo, palm cord, leaf, petal, paper.
Sign of life: the tag hung slightly crooked, a spent bloom and a yellow leaf in the saucer, salt marks on the pot foot.
Print: tag, stamp on the pot, leaf veins, flower rays.
Budget: 18,000 triangles, texture 2048 (writing and many small leaves).
"""
from kit import *

NAME = "morning_glory"
SIZE = (.40, .40, .81)
BUDGET = 20000
TEXTURE = 2048
CLOSE = [(0, -.14, .52), (0, -.13, .17)]

rng = random.Random(7)
Z = Vector((0, 0, 1))


def trellis(z):
    """Radius of the cane cage at height z."""
    return .072 + (z - .15) * .08


def around(deg, r, z):
    return Vector((math.cos(R(deg)) * r, math.sin(R(deg)) * r, z))


def surface(name, verts, uvs, faces, front, back=None, gap=.0004):
    """A two-sided skin with its own picture coordinates."""
    d = bpy.data.meshes.new(name); d.from_pydata(verts, [], faces); d.update(); n = [Vector(v.normal) for v in d.vertices]
    for far in (0, 1):
        d = bpy.data.meshes.new(name); d.from_pydata([p - k * gap * far for p, k in zip(verts, n)], [], [f[::-1] for f in faces] if far else faces)
        uv = d.uv_layers.new(name="Src")
        for l in d.loops: uv.data[l.index].uv = uvs[l.vertex_index]
        for p in d.polygons: p.use_smooth = True
        L.put(name, d, back if far and back else front)


# ---- A three-lobed morning glory leaf; picture coordinates as in the art script
HALF = [(0, .17), (.14, .01), (.34, .03), (.5, .24), (.53, .41), (.32, .47), (.2, .56), (.21, .72), (.11, .9), (0, 1.04)]
RIM = HALF + [(-x, y) for x, y in HALF[-2:0:-1]]


def lobed(base, along, normal, size, m, cup=.2, droop=.22):
    t = Vector(along).normalized(); n = Vector(normal); n = (n - t * n.dot(t)).normalized(); s = t.cross(n)
    flat = [(0, .42)] + RIM
    at = [Vector(base) + s * x * size + t * (y - .17) * size + n * size * (cup * abs(x) - droop * (y - .17) ** 2) for x, y in flat]
    uv = [((x + .55) / 1.1, y / 1.05) for x, y in flat]
    k = len(RIM); faces = []
    for i in range(k):
        j = (i + 1) % k
        faces.append((0, 1 + i, 1 + j))
    a, b, c = (at[v] for v in faces[0])
    if (b - a).cross(c - a).dot(n) < 0: faces = [f[::-1] for f in faces]
    surface("Leaf", at, uv, faces, m)


def flower(at, facing, rad, m, twist):
    """A trumpet: a round, faintly five-cornered mouth narrowing to a pale tube."""
    z = Vector(facing).normalized(); x = z.orthogonal().normalized(); y = z.cross(x); n = 25
    rings = [(.07, -.62), (.16, -.32), (.4, -.12), (.72, .01), (1.0, 0)]
    at_, uv, faces = [], [], []
    for j, (q, h) in enumerate(rings):
        for i in range(n):
            a = i / n * math.tau; c = math.cos(5 * a - math.pi / 2); r = rad * q * (1 + .07 * c * q ** 3)
            wave = rad * .07 * c * q ** 3
            at_.append(Vector(at) + (x * math.cos(a + twist) + y * math.sin(a + twist)) * r + z * (h * rad + wave))
            uv.append((.5 + .49 * q * math.cos(a), .5 + .49 * q * math.sin(a)))
    for j in range(len(rings) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            faces += [(a, a + n, b + n), (a, b + n, b)]
    at_.append(Vector(at) - z * .66 * rad); uv.append((.5, .5))
    faces += [(len(at_) - 1, (i + 1) % n, i) for i in range(n)]  # wound against the wall's first edge
    surface("Petal", at_, uv, faces, m)
    pipe("Stamen", [Vector(at) - z * rad * .62, Vector(at) - z * rad * .4], .0016, mat("Stamen petal", "FFF6CC"), 0, False, [.8, 1.5], 4)
    tail = Vector(at) - z * .62 * rad
    return tail


def stem(pts, r, taper=None, sides=4):
    pipe("Stem", pts, r, VINE, 0, False, taper, sides).data.use_fill_caps = False  # ends are buried; caps were hundreds of specks in the picture


def bud(at, direction, long, m):
    d = Vector(direction).normalized()
    o = spin("Bud", [(.0022, 0), (.0075, long * .28), (.0062, long * .6), (0, long)], m, at, 9)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for k in range(4):
        side = d.orthogonal().normalized(); side.rotate(Matrix.Rotation(k * math.pi / 2, 3, d))
        stem([Vector(at) - d * .003, Vector(at) + d * long * .18 + side * .008, Vector(at) + d * long * .5 + side * .009], .0018, [1.3, 1, .1], 3)


def build():
    global VINE
    # hundreds of leaves and stalks: pack them by their real outlines, or two thirds of the picture stays empty
    pack = L.bpy.ops.uv.pack_islands
    L.bpy.ops.uv.pack_islands = lambda **kw: pack(**dict(kw, shape_method='CONCAVE', margin_method='FRACTION', margin=.0007))
    bamboo = mat("Bamboo cane", "D3B877", "B39355", 'wood', 'Z', .4)
    cord = mat("Palm fibre cloth cord", "4A3222", "2E1F15", 'cloth')
    VINE = mat("Vine stem leaf", "63883C", "4E6E30")
    soil = mat("Potting soil", "5A4030", "3A281D")
    la, lb, ly = (uvpic(n) for n in ("leaf_a", "leaf_b", "leaf_y"))
    petal = {k: uvpic("fl_" + k, "petal") for k in ("blue", "purple", "pink")}

    # ---- Saucer and pot
    saucer = glaze("Saucer ceramic", "3F66A0", "1F3764", "7A9CC8", .1)
    under = lambda p, n: n.z < -.9 and p.z < .013
    dish = spin("Saucer", [(.092, 0), (.108, .003), (.132, .02), (.135, .028), (.128, .030), (.121, .022), (.104, .012), (0, .012)], saucer, steps=40)
    drop(dish, lambda p, n: n.z < -.9 and p.z < .001)
    spin("Saucer band", [(.1275, .0285), (.1322, .0285), (.1312, .0308), (.1285, .0308), (.1275, .0285)], mat("White glaze ceramic", "E8E4D8"), steps=40)
    pot = clay("Terracotta pot", "BC6A45")
    body = spin("Pot", [(.076, .012), (.081, .018), (.102, .142), (.113, .145), (.116, .150), (.116, .174), (.112, .178), (.103, .178), (.099, .172), (.094, .14), (0, .14)], pot, steps=40)
    drop(body, lambda p, n: under(p, n) or (n.z > .9 and .13 < p.z < .15))
    spin("Pot ridge", [(.096, .116), (.1005, .119), (.099, .124), (.096, .123), (.096, .116)], pot, steps=40)
    decal(pot, "salt", (-.11, .012, .11, .07))
    decal(pot, "seal", (-.012, .045, .058, .115))

    # ---- Soil, gravel, fertiliser
    earth = spin("Soil", [(.098, .14), (.096, .158), (.07, .166), (.035, .164), (0, .17)], soil, steps=28)
    drop(earth, lambda p, n: n.z < -.9)
    gravel = [mat("Pale stone gravel", "BCAE96", "9A8C76"), mat("Brown stone gravel", "8A6248", "6C4A36"), mat("Fertiliser stone pellet", "D9CFA8")]
    for i in range(22):
        a = i * 137.5; r = .087 * math.sqrt((i + 1) / 24); s = rng.uniform(.005, .0095)
        blob_at = around(a, r, .1665 - r * .06)
        spin("Gravel", [(0, -s * .6), (s, -s * .1), (s * .7, s * .45), (0, s * .6)], gravel[2 if i % 8 == 3 else i % 2], blob_at, 7, (rng.uniform(-.3, .3), rng.uniform(-.3, .3), a))

    # ---- Canes, hoops, ties
    canes = (90, 210, 330)
    for deg in canes:
        foot, top = around(deg, trellis(.15), .15), around(deg, trellis(.755), .755)
        pipe("Cane", [foot, top], .0066, bamboo, sides=8)
        for z in (.27, .45, .63, .718):
            p = around(deg, trellis(z), z)
            pipe("Node", [p - Z * .004, p, p + Z * .004], .0079, bamboo, taper=[.85, 1, .85], sides=8).data.use_fill_caps = False
        spin("Cane end", [(.0064, 0), (.0068, .002), (.0045, .004), (0, .0025)], mat("Bamboo cut end", "EAD9A6", look='wood'), top - Z * .001, 12)
    for z, lean in ((.38, .004), (.535, -.005), (.69, .003)):
        r = trellis(z) + .007
        for k in range(8):  # in short arcs: a whole ring leaves a hole in the picture that nothing else can fill
            pipe("Hoop", [around(a, r, z + lean * math.cos(R(a))) for a in range(k * 45, k * 45 + 46, 9)], .0042, bamboo, sides=6).data.use_fill_caps = False
        for deg in canes:
            p = around(deg, trellis(z) + .003, z + lean * math.cos(R(deg)))
            out = around(deg, 1, 0); side = Z.cross(out)
            for tilt in (-1, 1):
                pipe("Tie", [p + (out * math.cos(k / 8 * math.tau) * .0115 + side * math.sin(k / 8 * math.tau) * .0095 + Z * tilt * .005 * math.sin(k / 8 * math.tau)) for k in range(8)], .0017, cord, closed=True, sides=4)
            pipe("Tie end", [p + out * .0115, p + out * .016 - Z * .012 + side * .006], .0015, cord, sides=4).data.use_fill_caps = False

    # ---- Flowers: (angle, height, colour, radius, look up)
    blooms = [(262, .545, "blue", .050, .12), (228, .395, "purple", .044, .25), (306, .625, "pink", .042, .2), (318, .435, "blue", .046, .15),
              (214, .615, "purple", .039, .3), (288, .285, "pink", .043, .45), (8, .53, "purple", .043, .2), (62, .37, "blue", .045, .3),
              (118, .60, "pink", .042, .2), (165, .44, "blue", .043, .2), (350, .30, "purple", .037, .4)]
    heads = []
    for k, (deg, z, colour, rad, lift) in enumerate(blooms):
        out = around(deg, 1, 0); p = around(deg, trellis(z) + .075, z)
        face = out + Z * lift + Vector((0, -.35, 0)) * max(0, -out.y + .3)
        tail = flower(p, face, rad, petal[colour], rng.random())
        root = around(deg - 14, trellis(z - .035) + .004, z - .035)
        stem([root, root.lerp(tail, .55) + Z * .006, tail + face.normalized() * .002], .0026, [1, .9, 1.3])
        heads.append(p)

    # ---- Vines: each starts at a cane foot and winds up round the cage
    vines = []
    for k, (start, turn, top) in enumerate(((215, 340, .72), (335, 300, .62), (95, 330, .68))):
        def path(u, start=start, turn=turn, top=top, k=k):
            z = .158 + (top - .158) * u
            return around(start + turn * u + 9 * math.sin(u * 23 + k), trellis(z) + .006 + .006 * math.sin(u * 31 + k * 2), z)
        stem([path(i / 44) for i in range(45)], .0033, [1.2, 1, .8, .5], 5)
        vines.append(path)
        end = path(1); d = (path(1) - path(.96)).normalized(); side = d.orthogonal().normalized(); other = d.cross(side)
        stem([end + d * t * .07 + Z * t * .035 + (side * math.cos(t * 17) + other * math.sin(t * 17)) * .012 * t for t in (i / 14 for i in range(15))], .0015, [1, .5])

    # ---- Buds and tendrils
    for deg, z, colour in ((245, .645, "blue"), (336, .555, "pink"), (196, .50, "purple"), (275, .46, "pink"), (40, .635, "blue"), (140, .29, "purple")):
        out = around(deg, 1, 0); root = around(deg, trellis(z) + .004, z); p = around(deg + 6, trellis(z) + .062, z + .028)
        stem([root, root.lerp(p, .6) - Z * .002, p], .0024)
        bud(p, out * .25 + Z, .046, mat("Bud petal " + colour, {"blue": "4A72D0", "pink": "DE4C7E", "purple": "8440AE"}[colour]))
        heads.append(p + Z * .02)
    for deg, z in ((230, .665), (300, .49), (10, .63), (170, .655), (250, .255)):
        a = around(deg, trellis(z) + .005, z); out = around(deg, 1, 0); side = Z.cross(out)
        stem([a + out * t * .055 + Z * (t * .045) + (side * math.cos(t * 15) + Z * math.sin(t * 15)) * .011 * t for t in (i / 13 for i in range(14))], .0013, [1, .5])

    # ---- Leaves on stalks, keeping clear of the flowers and the tag
    placed = []
    def add(path, u, deg_off, size, m):
        root = path(u); deg = math.degrees(math.atan2(root.y, root.x)) + deg_off; out = around(deg, 1, 0); side = Z.cross(out)
        base = root + out * rng.uniform(.026, .056) + Z * rng.uniform(.004, .022)
        along = out * .45 - Z * rng.uniform(-.25, 1.0) + side * rng.uniform(-1.1, 1.1)  # not all hanging the same way
        mid = base + along.normalized() * size * .45
        if mid.y < -.055 and mid.z < .215 and mid.x > -.075: return False
        if any((mid - h).length < .046 + size * .1 for h in heads): return False
        if mid.y < -.1 and -.12 < mid.x < -.02 and .19 < mid.z < .35: return False
        if any((mid - q).length < size * .27 for q in placed): return False
        placed.append(mid)
        stem([root, root.lerp(base, .5) + Z * .008, base], .0019)
        lobed(base, along, out * .8 + Z * rng.uniform(.25, 1.2) + side * rng.uniform(-.35, .35), size, m, rng.uniform(.1, .3), rng.uniform(.1, .3))
        return True

    count = 0
    for tries in range(2400):
        u = rng.random() ** 1.3; path = vines[tries % 3]; z = path(u).z
        size = rng.choice((.108, .09, .072)) * (1.08 - .32 * u)
        m = lb if (u > .72 or rng.random() < .2) else la
        if count in (9, 67): m = ly
        count += add(path, u, rng.uniform(-55, 55), size, m)
        if count >= 112: break

    # ---- The market tag, tied to the lowest hoop and a little crooked
    hang = around(247, trellis(.38) + .008, .378)
    top = Vector((-.066, -.16, .334))
    pipe("Tag cord", [hang, hang.lerp(top, .6) + Vector((0, -.014, .004)), top - Z * .006], .0014, cord, sides=5)
    box("Tag", (.072, .0016, .144), (top.x, top.y, top.z - .144), pic("tag"), .0004, (R(-4), R(6), R(-12)))

    # ---- A spent bloom and a fallen leaf in the saucer
    spent = mat("Wilted petal", "7E4A94", "A9789F")
    p = around(300, .109, .019)
    q = [p + Vector((-.026, -.004, 0)), p + Vector((-.008, .001, .003)), p + Vector((.01, 0, .002)), p + Vector((.024, .007, .001))]
    pipe("Spent bloom", q, .0075, spent, taper=[.25, .55, 1.25, .5], sides=9)
    pipe("Spent tube", [q[0] + Vector((-.01, -.004, -.001)), q[0] + Vector((.002, 0, 0))], .0025, mat("Wilted petal pale", "D9C9C0"), sides=5)
    lobed((-.07, -.085, .0235), (-.5, .7, 0), (0, 0, 1), .05, ly, .12, .03)
