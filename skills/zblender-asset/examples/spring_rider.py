"""PLAN
Shape: a chubby panda hugging a fat yellow coil spring on a round steel foot, with a huge head.
Silhouette: two round black ears on a big head, handle bars sticking out sideways, the coil and the flat base disc.
Parts: ground plate, anchor bolts, spring, spring clamps, mount plate, body, head, ears, arms, hind legs, tail,
  eyes + highlights, nose, saddle + stitching + back roll, handle bar + flanges + grips, foot bar + grips,
  neckerchief + neck band + brass bell, bamboo sprig, name plate.
Materials: glossy enamel on fibreglass, yellow sprung steel, dull galvanised plate, red rubber and vinyl, cotton
  gingham, brass, painted bamboo leaves.
Life: a child's sticking plaster on the forehead, a bamboo sprig in its mouth.
Print: face, paw pads, a number star, the playground's age plate, gingham, leaf veins.
Kept from the old one: black and white panda, yellow spring, red grips and saddle, size, floor, facing -Y."""
from kit import *
from kit import _finish, _math, _node
import library as L
NAME = "spring_rider"
SIZE = (.58, .82, 1.03)
BUDGET = 19500
TEXTURE = 2048
CLOSE = [(0, -.33, .76), (.05, -.1, .2)]


def band(m, y0, y1, slant, colour):
    """Paints a black saddle of fur over the shoulders: everything with y0 < y + slant * (z - .6) < y1."""
    t = m.node_tree; goal = _finish(m); c = goal.links[0].from_socket
    g = _node(t, "ShaderNodeNewGeometry"); s = _node(t, "ShaderNodeSeparateXYZ"); t.links.new(g.outputs["Position"], s.inputs[0])
    v = _math(t, 'ADD', s.outputs[1], _math(t, 'MULTIPLY', _math(t, 'SUBTRACT', s.outputs[2], .6), slant))
    f = _math(t, 'MULTIPLY', _math(t, 'GREATER_THAN', v, y0), _math(t, 'LESS_THAN', v, y1))
    t.links.new(L.mix(t, 'MIX', f, c, rgb(colour)), goal); return m


def build():
    WHITE, BLACK = "F4F0E4", "2B2A33"
    white = lambda n: plastic(n + " enamel", WHITE, "E9E2D0")
    black = lambda n: plastic(n + " enamel", BLACK, "24232B", scuffs=.12)
    steel_dull = mat("Galvanised steel", "8E949C", "6E737C", wear=.6)
    bolt_m = mat("Bolt steel", "C3C7CC", "9A9EA6", wear=.5)
    yellow = mat("Yellow sprung steel paint", "FFD53A", "F5BE22", wear=.2)
    red = plastic("Red rubber", "D5392E", "B52C25")
    brass = mat("Brass bell", "E3B54A", "B98A2C", wear=.6)

    # ---- ground plate ----
    spin("Ground plate", [(.238, 0), (.24, .006), (.232, .016), (.12, .02), (.112, .034), (.1, .036)], steel_dull, steps=36)
    for i in range(4):
        a = R(45 + 90 * i); x, y = math.cos(a) * .185, math.sin(a) * .185
        spin("Washer", [(.022, .012), (.022, .022), (.017, .023)], bolt_m, (x, y, 0), 16)
        spin("Anchor bolt", [(.014, .02), (.014, .033), (.01, .036)], bolt_m, (x, y, 0), 6, (0, 0, a))
    box("Park plate", (.21, .105, .006), (0, -.176, .018), pic("panda_plate", "XY", made="enamel"), .001, (0, 0, R(-3)))

    # ---- spring ----
    n = 120; pts = []
    for i in range(n + 1):
        a = i / 20 * math.tau; f = i / n; rr = .098 - .03 * math.sin(math.pi * f) * .5 - .006 * f
        pts.append((math.cos(a) * rr, math.sin(a) * rr, .05 + f * .30))
    pipe("Spring", pts, .018, yellow, sides=10)
    for z, r in ((.033, .118), (.35, .112)):
        spin("Spring clamp", [(r - .006, z), (r, z + .006), (r, z + .022), (r - .01, z + .028), (.04, z + .03)], steel_dull, steps=28)
    spin("Mount plate", [(.118, .378), (.135, .386), (.135, .4), (.1, .415), (.06, .44)], black("Mount"), steps=28)
    for i in range(6):
        a = R(60 * i + 20); spin("Clamp bolt", [(.011, 0), (.011, .01), (.007, .013)], bolt_m, (math.cos(a) * .09, math.sin(a) * .09, .06), 6)

    # ---- body ----
    bm = band(white("Body"), -.105, .03, .22, BLACK)
    decal(bm, "panda_star", (.048, .598, .158, .708), 'X', soft=.25)
    decal(bm, "panda_star", (-.158, .598, -.048, .708), '-X', soft=.25)
    body = blob("Body", [((0, .07, .565), (.175, .23, .17)), ((0, -.11, .57), (.152, .15, .15)), ((0, .15, .56), (.165, .15, .15))], bm, .012, 6, .17)
    bs = skin(body)

    # ---- head ----
    hm = white("Head"); decal(hm, "panda_face", (-.22, .60, .22, 1.0), '-Y', soft=.15)
    head = blob("Head", [((0, -.235, .805), (.19, .165, .165)), ((-.075, -.25, .755), (.125, .13, .105)), ((.075, -.25, .755), (.125, .13, .105)),
                         ((0, -.365, .742), (.085, .062, .057))], hm, .0095, 5, .17)
    hs = skin(head)
    for s in (-1, 1):
        blob("Ear", [((s * .135, -.205, .955), (.068, .042, .068))], black("Ear"), .009, 3, .2)
        eye = button("Eye", hs, (s * .074, -1, .822), .052, .062, .024, mat("Glass eye", "17151D", "0E0D12", wear=0), steps=24)
        ys = skin(eye)
        button("Glint", ys, (s * .074 - .009, -1, .836), .019, .021, .005, mat("White eye glint glass", "FFFFFF", "F4F8FF", wear=0), steps=14)
        button("Small glint", ys, (s * .074 + .010, -1, .808), .008, .008, .003, mat("White eye glint glass", "FFFFFF"), steps=10)
    button("Nose", hs, (0, -1, .772), .058, .036, .022, mat("Glossy nose enamel", "1D1B22", "121117", wear=.2), steps=24)

    # ---- arms and legs ----
    am = black("Arm"); decal(am, "panda_hands", (-.28, .36, .28, .66), '-Y', soft=.3)
    lm = black("Leg"); decal(lm, "panda_feet", (-.30, .34, .30, .60), '-Y', soft=.3)
    for s in (-1, 1):
        blob("Arm", [((s * .128, -.05, .625), (.062, .075, .085)), ((s * .150, -.115, .555), (.062, .068, .075)), ((s * .156, -.145, .525), (.064, .066, .072)), ((s * .162, -.175, .495), (.064, .062, .07)), ((s * .139, -.083, .59), (.064, .07, .08)),
                     ((s * .168, -.212, .465), (.072, .056, .068))], am, .01, 12, .15)
        blob("Hind leg", [((s * .125, .19, .535), (.082, .11, .11)), ((s * .165, .14, .48), (.07, .09, .075)),
                          ((s * .19, .092, .455), (.08, .062, .08))], lm, .0105, 12, .15)
    blob("Tail", [((0, .305, .615), (.052, .055, .048)), ((0, .288, .598), (.045, .045, .04))], white("Tail"), .009, 3, .2)

    # ---- saddle ----
    def seat(u, v, lift):
        half = .10 - .022 * v + .012 * math.sin(math.pi * v)
        x = (2 * u - 1) * half; y = .0 + .205 * v
        p, nn = onto(bs, (x, y, 2), (0, 0, -1))
        return p + nn * (lift + .014 * (v ** 4) + .006 * (1 - v) ** 4)
    up(sheet("Saddle", lambda u, v: seat(u, v, .008), 10, 10, .012, plastic("Red vinyl leather", "C8322C", "A8261F"), subdiv=0))
    ss = skin(bpy.data.objects["Saddle"])
    thread = mat("Cream thread cloth", "F6E7C4", "E8D5A8", wear=0)
    loop = [(-.078, .018), (.078, .018), (.078, .10), (.068, .18), (-.068, .18), (-.078, .10)]
    stitches(ss, [(x, y, 2) for x, y in loop], thread, direction=(0, 0, -1), dash=.019, gap=.012, r=.0019, closed=True)
    pipe("Saddle back roll", [seat(i / 12, 1, .012) for i in range(13)], .016, red, sides=10)
    pipe("Saddle front roll", [seat(i / 12, 0, .008) for i in range(13)], .009, red, sides=8)

    # ---- handle bar through the head ----
    hz, hy = .775, -.165
    pipe("Handlebar", [(-.27, hy, hz), (.27, hy, hz)], .0145, bolt_m, sides=12)
    pipe("Foot bar", [(-.27, -.02, .42), (.27, -.02, .42)], .0145, bolt_m, sides=12)
    for s in (-1, 1):
        hit = onto(hs, (s * 1, hy, hz), (-s, 0, 0))[0]
        spin("Bar flange", [(.034, -.006), (.033, .006), (.022, .012), (.018, .013)], steel_dull, (hit.x, hy, hz), 20, (0, R(90 * s), 0))
        for x0, z, y in ((.202, hz, hy), (.200, .42, -.02)):
            spin("Grip", [(.022, 0), (.027, .004), (.027, .01), (.021, .014), (.0225, .024), (.019, .033), (.0225, .042), (.019, .051), (.0225, .060),
                          (.021, .070), (.028, .075), (.028, .083), (.02, .09)], red, (s * x0, y, z), 14, (0, R(90 * s), 0))

    # ---- neckerchief and bell ----
    cm = pic("panda_gingham", "XZ", made="cloth")
    def bib(u, v):
        half = .128 * (1 - v) + .004
        x = (2 * u - 1) * half; z = .668 - .158 * v - .012 * (1 - (2 * u - 1) ** 2) * (1 - v)
        hit = bs.ray_cast(Vector((x, -1, min(z, .66))), Vector((0, 1, 0)))[0]
        y = hit.y if hit else -.22
        return (x, y - .009 - .004 * math.sin(u * 19) * v, z)
    sheet("Neckerchief", bib, 10, 8, .005, cm, subdiv=0)
    pipe("Neck band", [(-.135, -.175, .675), (-.095, -.262, .662), (0, -.292, .648), (.095, -.262, .662), (.135, -.175, .675)], .014, cm, .05, sides=10)
    spin("Bell", [(0, 0), (.02, .004), (.029, .018), (.028, .034), (.016, .048), (.006, .052)], brass, (0, -.291, .584), 20)
    spin("Bell band", [(.029, .022), (.0325, .026), (.029, .030), (.027, .026), (.029, .022)], brass, (0, -.291, .584), 20)
    pipe("Bell slit", [(-.016, -.3145, .594), (0, -.3185, .592), (.016, -.3145, .594)], .0035, mat("Dark brass slot metal", "4A3410"), sides=6)
    pipe("Bell loop", [(0, -.291, .632), (0, -.292, .655)], .005, brass, sides=8)

    # ---- bamboo sprig held in the mouth ----
    green = mat("Bamboo stem enamel", "7FAE3E", "5F8E2C", wear=.5)
    stem = [(-.014, -.405, .728), (.004, -.43, .721), (.055, -.428, .712), (.12, -.395, .698), (.17, -.365, .695), (.205, -.345, .708)]
    pipe("Bamboo stem", stem, .0085, green, .03, sides=8)
    for x, y, z in ((.085, -.413, .705), (.205, -.345, .708)):
        spin("Bamboo knot", [(.009, -.005), (.012, 0), (.009, .005)], green, (x, y, z), 10, (0, R(90), R(25)))
    leaf_m = uvpic("panda_leaf")
    for at, d, ln, w, dr in (((.204, -.346, .709), (.45, -.15, .6), .095, .038, .35), ((.202, -.346, .706), (.75, -.25, -.25), .095, .042, .25),
                             ((.155, -.374, .696), (.25, -.2, -.9), .09, .034, .1)):
        blade(at, d, ln, w, leaf_m, droop=dr)
