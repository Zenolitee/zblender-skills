"""A corner-shop till, seen by the customer from -Y (display, name plate, lucky cat, coin tray); the cashier at +Y (keys, screen, drawer).
Shape: a coral cash drawer, a cream wedge sloping down to the cashier, a leaning screen, a display on a chrome stalk, a coin tray in front.
Silhouette: the wedge, the stalk display, the curling receipt.
Parts: feet, drawer case, drawer front + pull + lock with key, bell and tag, deck, body, key bed, typewriter keys, coloured department keys,
big total key, screen on a neck, printer + receipt, customer display, name plate with screws, maker plate, vents, taped card, sticky note,
lucky cat with bell and gold coin, ridged rubber coin tray with coins.
Materials: coral enamel, cream enamel, chrome, dark plastic, teal rubber, paper, brass, white porcelain glaze.
Life: a card taped crooked, a sticky note, the key left in the drawer, change in the tray."""
from kit import *
NAME = "cash_register"
SIZE = (.43, .605, .46)
BUDGET = 15000
TEXTURE = 2048
CLOSE = [(0, -.17, .27), (-.07, -.3, .03)]

A = math.atan2(.112, .22)                      # slope of the key deck
def on(x, s, up):                              # a place on the deck: s metres down the slope from its middle, up = out of it
    return Vector((x, .06 + s * math.cos(A) + up * math.sin(A), .206 - s * math.sin(A) + up * math.cos(A)))


def build():
    cream = plastic("Cream enamel", "F3E6CC", scuffs=.4)
    coral = plastic("Coral enamel", "D9505C", scuffs=.6)
    dark = plastic("Charcoal plastic", "3C3F55", scuffs=.15)
    chrome = mat("Chrome steel", "CDD2DA", "A9AFBA", wear=.5)
    brass = mat("Brass metal", "E0B050", "B8862C", wear=.6)
    rubber = plastic("Teal rubber plastic", "55AFA2", scuffs=.2)
    paper = mat("Paper", "FFFBF0", "F2EBDD", wear=.05)
    W = math.pi

    # ---- drawer ----
    for x in (-.17, .17):
        for y in (-.17, .17): spin("Foot", [(.018, 0), (.022, .003), (.02, .012)], dark, (x, y, 0), 12)
    box("Drawer case", (.42, .42, .098), (0, 0, .009), coral, .016, seg=3)
    box("Drawer gap", (.392, .006, .072), (0, .2085, .022), dark, .001, seg=1)
    box("Drawer front", (.38, .012, .062), (0, .213, .027), cream, .006, seg=2)
    pipe("Drawer pull", [(-.065, .216, .058), (-.065, .232, .058), (.065, .232, .058), (.065, .216, .058)], .0055, chrome, bend=.009, sides=8)
    spin("Lock", [(.013, 0), (.013, .005), (.009, .007), (0, .007)], chrome, (.142, .218, .06), 16, (R(-90), 0, 0))
    box("Key blade", (.003, .016, .009), (.142, .229, .0555), brass, .001, seg=1)
    pipe("Key bow", [(.142, .236 + .002 * math.sin(i / 10 * math.tau), .06 + .011 * math.cos(i / 10 * math.tau) * 1) if False else (.142 + .010 * math.sin(i / 10 * math.tau), .237, .06 + .010 * math.cos(i / 10 * math.tau)) for i in range(10)], .0028, brass, closed=True, sides=6)
    pipe("Cord", [(.135, .237, .055), (.122, .239, .046), (.118, .239, .036)], .0012, coral, sides=4)
    box("Key tag", (.024, .002, .036), (.114, .2395, .004), pic("tag", "XZ", True), .0005, (0, R(9), 0), seg=1)
    pipe("Cord 2", [(.148, .237, .054), (.158, .234, .044), (.16, .232, .034)], .0012, coral, sides=4)
    spin("Bell", [(.011, 0), (.012, .003), (.009, .013), (.004, .017), (0, .018)], brass, (.16, .232, .018), 14)

    box("Deck lip", (.424, .424, .01), (0, 0, .104), chrome, .0035, seg=2)
    box("Deck", (.405, .405, .01), (0, 0, .111), cream, .004, seg=2)

    # ---- body ----
    side = rounded([(-.178, .118), (.168, .118), (.168, .152), (.15, .1575), (-.05, .26), (-.165, .264), (-.178, .25)], .012)
    body = plate("Body", side, .366, cream, (0, 0, 0), (0, 0, R(90)), .012)
    bs = skin(body)
    for s in (-1, 1):                                                  # coral cheeks
        plate("Cheek", rounded([(-.155, .132), (.13, .132), (.13, .145), (-.055, .238), (-.155, .242)], .014), .006, coral, (s * .1835, 0, 0), (0, 0, R(90)), .002)
    for i in range(6): box("Vent", (.004, .007, .05), (.1872, -.125 + i * .018, .158), dark, .0015, (R(-12), 0, 0), seg=1)
    # the card taped to the other cheek, a little crooked
    box("Card", (.0012, .112, .08), (-.1876, -.07, .143), pic("note", "YZ", True), .0002, (R(6), 0, 0), seg=1)
    for y, z in ((-.116, .219), (-.026, .2285)): box("Tape", (.0008, .03, .014), (-.1885, y, z - .007), mat("Masking paper", "E9D9A6", "DCC98E", wear=0), 0, (R(28), 0, 0))

    # name plate for the customer
    y = onto(bs, (-.035, -1, .185))[0].y
    box("Plate rim", (.262, .006, .097), (-.035, y - .001, .137), brass, .003, seg=2)
    box("Name plate", (.25, .002, .086), (-.035, y - .0045, .1425), pic("nameplate"), .0003, seg=1)
    for x in (-.157, .087):
        for z in (.147, .224): spin("Screw", [(.0036, 0), (.0034, .0018), (0, .0028)], brass, (x, y - .0052, z), 8, (R(90), 0, 0))
    box("Maker plate", (.092, .002, .023), (.105, -.2108, .045), pic("maker"), .0006, seg=1)
    for i in range(3): box("Grip line", (.13, .002, .004), (-.08, -.2102, .042 + i * .012), chrome, .0008, seg=1)

    # ---- keys ----
    tilt = (-A, 0, 0)
    box("Key surround", (.346, .224, .008), on(0, 0, -.008), chrome, .004, tilt)
    box("Key bed", (.332, .21, .008), on(0, 0, -.0065), dark, .003, tilt)
    rows = (-.069, -.023, .023, .069)
    def cap(name, x, s, w, d, m, print_):
        box(name + " stem", (w * .55, d * .55, .01), on(x, s, 0), chrome, .001, tilt, seg=1)
        box(name, (w, d, .008), on(x, s, .008), pic(print_, "XY", made="plastic"), .0028, tilt, seg=1)
    for i in range(12):                                                # round typewriter keys
        x, s = (-.019, -.058, -.097)[i % 3], rows[i // 3]
        spin("Key stem", [(.005, 0), (.005, .008)], chrome, on(x, s, 0), 8, tilt)
        spin("Key ring", [(.0125, 0), (.0172, .002), (.0172, .0055), (.0145, .007), (.0135, .0055)], chrome, on(x, s, .0065), 14, tilt)
        spin("Key cap", [(.0142, 0), (.0142, .005), (.0132, .0065)], pic(f"num{i}", "XY", made="plastic"), on(x, s, .0095), 14, tilt)
    for i in range(8): cap("Dept key", (.136, .091)[i % 2], rows[i // 2], .037, .035, None, f"dept{i}")
    for i in range(4): cap("Function key", .04, rows[i], .032, .032, None, f"fn{i}")
    cap("Clear key", -.14, rows[0], .032, .032, None, "clear")
    cap("Subtotal key", -.14, rows[1], .034, .035, None, "sub")
    cap("Total key", -.14, (rows[2] + rows[3]) / 2, .038, .078, None, "total")

    # ---- the cashier's screen ----
    z0 = onto(bs, (0, -.092, 1), (0, 0, -1))[0].z
    spin("Neck", [(.03, 0), (.022, .006), (.014, .016), (.014, .045)], dark, (0, -.095, z0 - .002), 20)
    pipe("Hinge", [(-.045, -.093, .297), (.045, -.093, .297)], .011, chrome, sides=12)
    t = R(14); M = Matrix.Translation((0, -.092, .292)) @ Matrix.Rotation(t, 4, 'X')
    def lean(o, x, y, z, roll=0): o.matrix_world = M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(roll, 4, 'Y'); return o
    lean(box("Screen case", (.232, .028, .166), (0, 0, 0), dark, .012, seg=3), 0, 0, .083)
    lean(box("Screen", (.208, .003, .122), (0, 0, 0), pic("screen", "XZ", True, "glass"), .0006, seg=1), 0, .0145, .09)
    lean(spin("Power lamp", [(.0035, 0), (.003, .002), (0, .0026)], mat("Green lamp", "7CE8A0", wear=0), (0, 0, 0), 10), .09, .014, .014).matrix_world @= Matrix.Rotation(R(-90), 4, 'X')
    box("Sticky note", (.046, .0008, .046), (-.126, .2196, .036), pic("sticky", "XZ", True), 0, (0, R(-7), 0))
    lean(box("Screen badge", (.1, .0016, .032), (0, 0, 0), pic("maker"), .0004, seg=1), 0, -.0145, .1)

    # ---- receipt printer ----
    zp = onto(bs, (-.142, -.105, 1), (0, 0, -1))[0].z
    box("Printer", (.096, .12, .058), (-.142, -.108, zp - .005), cream, .02, seg=3)
    top = zp - .005 + .058
    box("Printer lid", (.078, .075, .006), (-.142, -.128, top - .002), coral, .0028, seg=2)
    box("Slot", (.066, .012, .004), (-.142, -.074, top - .002), dark, .001, seg=1)
    def paper_at(u, v):
        return Vector((-.142 + (u - .5) * .054, -.074 + .075 * v ** 2, top - .002 + .13 * v - .045 * v ** 3))
    patch("Receipt", lambda u, v: paper_at(1 - u, v), 3, 12, uvpic("receipt", "paper"), back=uvpic("receipt_back", "paper"))

    # ---- the customer's display ----
    px, py = .14, -.17
    zd = onto(bs, (px, py, 1), (0, 0, -1))[0].z
    spin("Post foot", [(.024, 0), (.022, .008), (.012, .014), (.01, .02)], chrome, (px, py, zd - .002), 18)
    pipe("Post", [(px, py, zd), (px, py, .39)], .0095, chrome, sides=12)
    spin("Post collar", [(.0125, 0), (.0135, .004), (.0125, .008)], brass, (px, py, .345), 14)
    box("Display", (.162, .044, .075), (.134, py, .38), cream, .016, seg=3)
    box("Display bezel", (.14, .006, .056), (.134, py - .021, .3895), dark, .004, seg=2)
    box("Display glass", (.128, .002, .048), (.134, py - .0245, .3935), pic("display", made="glass"), .0004, seg=1)
    box("Back bezel", (.078, .004, .044), (.171, py + .0215, .3955), dark, .003, seg=1)
    box("Back glass", (.068, .0016, .034), (.171, py + .0238, .4005), pic("display_back", "XZ", True, "glass"), .0004, seg=1)
    box("Display cap", (.12, .03, .006), (.134, py, .453), coral, .0028, seg=2)

    # ---- lucky cat ----
    cx, cy = -.018, -.163
    zc = onto(bs, (cx, cy, 1), (0, 0, -1))[0].z
    white = glaze("White porcelain", "FBF7EE", "E8DFD0", size=.1)
    face = glaze("White porcelain face", "FBF7EE", "EEE6D8", size=.1)
    red = plastic("Red lacquer", "C62F3C", scuffs=.1)
    spin("Cushion", [(.028, 0), (.036, .004), (.034, .009), (.02, .011)], red, (cx, cy, zc - .001), 24)
    b = zc + .008
    blob("Cat body", [((cx, cy, b + .022), (.027, .022, .025)), ((cx, cy - .002, b + .036), (.02, .018, .018)), ((cx - .016, cy - .006, b + .008), (.012, .014, .01)), ((cx + .016, cy - .006, b + .008), (.012, .014, .01))], white, .0032, smooth=4, thin=.22)
    hz = b + .064
    blob("Cat head", [((cx, cy - .002, hz), (.0295, .025, .0245)), ((cx - .012, cy - .006, hz - .006), (.018, .019, .016)), ((cx + .012, cy - .006, hz - .006), (.018, .019, .016))], face, .0028, smooth=4, thin=.3)
    for s in (-1, 1):
        plate("Ear", [(-.011, 0), (.011, 0), (s * .006, .022)], .009, white, (cx + s * .018, cy, hz + .016), (0, R(s * 12), 0), .002)
        plate("Inner ear", [(-.0055, .002), (.0055, .002), (s * .003, .015)], .0015, mat("Pink glaze", "F09AA6", wear=0), (cx + s * .018, cy - .0065, hz + .016), (0, R(s * 12), 0), .0003)
    blob("Raised paw", [((cx - .028, cy - .008, b + .036), (.009, .009, .012)), ((cx - .035, cy - .01, b + .054), (.0095, .009, .012)), ((cx - .037, cy - .012, b + .07), (.012, .01, .012))], white, .0028, smooth=3, thin=.3)
    blob("Low paw", [((cx + .019, cy - .016, b + .032), (.01, .01, .012)), ((cx + .012, cy - .022, b + .022), (.009, .008, .008))], white, .0028, smooth=3, thin=.3)
    pipe("Collar", [(cx + .0215 * math.cos(i / 18 * math.tau), cy - .002 + .0195 * math.sin(i / 18 * math.tau), hz - .022 + .002 * math.sin(i / 18 * math.tau)) for i in range(18)], .0035, red, closed=True, sides=8)
    spin("Cat bell", [(0, 0), (.0055, .002), (.007, .0065), (.0055, .011), (0, .013)], brass, (cx, cy - .025, hz - .035), 12)
    plate("Koban", [(.014 * math.cos(i / 20 * math.tau), .0185 * math.sin(i / 20 * math.tau)) for i in range(20)], .004, pic("koban", "XY", made="steel"), (cx + .001, cy - .0275, b + .019), (0, R(-10), 0), .001)
    for s in (hz,): decal(face, "catface", (cx - .024, s - .022, cx + .024, s + .018))

    # ---- coin tray ----
    tx, ty = -.085, -.298
    spin("Coin tray", [(.07, 0), (.078, .002), (.078, .012), (.0725, .0145), (.067, .012), (.064, .005), (0, .005)], rubber, (tx, ty, 0), 36)
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, y = (i + .5 * (j % 2)) * .0165, j * .0148
            if math.hypot(x, y) < .052: spin("Nub", [(.0038, 0), (.0028, .0028), (0, .0036)], rubber, (tx + x, ty + y, .0045), 6)
    def coin(x, y, z, r, face_, hole=0, tip=0):
        prof = [(hole, 0), (r - .001, 0), (r, .0008), (r, .0026), (r - .0012, .0034)]
        spin("Coin", prof + [(hole, .0034), prof[0]] if hole else prof + [(0, .0034)], pic(face_, "XY", made="enamel"), (tx + x, ty + y, z), 16, (R(tip), 0, 0))
    coin(-.029, .012, .0082, .0165, "coin500"); coin(.016, -.027, .0082, .0145, "coin5", .0038); coin(.029, .018, .0082, .0145, "coin100")
    coin(-.004, -.001, .0086, .015, "coin10"); coin(.0, .026, .0082, .013, "coin1"); coin(-.022, -.027, .0082, .0135, "coin100")
