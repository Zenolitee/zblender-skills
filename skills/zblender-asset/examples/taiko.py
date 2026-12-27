"""PLAN
Shape: a fat barrel drum lying front to back, its mitsudomoe head facing the viewer, cradled high on a splayed wooden
stand with skid feet. Silhouette: big round bulging body, iron ring handles hanging at both sides, A-shaped legs.
Parts: barrel, two hide heads with folded skirts, two rows of iron tacks on each, two ring handles on flower bosses, two
curved cradle boards, four splayed legs, two skids, side rails with wedges, front and back rails, stick shelf, two bachi
with cloth grips, iron straps and bolts, a name board, a tenugui draped over the shelf.
Materials: lacquered keyaki, pale cowhide, black iron, pale oak stand, white hinoki sticks, cotton towel, red cloth.
Sign of life: scuffed stick marks on the head, sticks left lying askew, a towel thrown over the shelf.
Print: mitsudomoe heads, zelkova grain, name board, towel.
Budget: 15,000 triangles, texture 2048.
"""
from kit import *

NAME = "taiko"
SIZE = (1.07, .95, 1.43)
BUDGET = 16000
TEXTURE = 2048
CLOSE = [(.05, -.45, .95), (.1, -.35, .28)]

CZ = .985                                   # drum axis height
HALF = .44                                  # half length of the wooden shell
FRAME = .27                                 # the two cradles stand at y = -+FRAME


def rad(a):
    """Radius of the shell at a along the axis: fat in the middle."""
    return .435 - .07 * (a / HALF) ** 2


def build():
    shell = pic("keyaki", "ROUND", made="lacquer wood")
    iron = mat("Black iron", "35302E", "242020", wear=.55)
    tack = mat("Tack iron", "4A423C", "2E2926", wear=.8)
    oak = {a: mat(f"Stand oak wood {a}", "C9995E", "9C6C3C", "wood", a, wear=.45) for a in "XYZ"}

    # ---- the shell, lying along y
    spin("Shell", [(rad(a), a) for a in [-HALF + i * HALF / 9 for i in range(19)]], shell, (0, 0, CZ), 48, (R(90), 0, 0))

    # ---- heads: skin stretched over each end, tacked down the side
    for s, key in ((1, "front"), (-1, "back")):                 # spin's +z turns to -y for s = 1
        hide = mat(f"Cowhide paper {key}", "E3CFA6", "CFB486", wear=.2)
        r0 = rad(HALF)
        prof = [(rad(.335) - .002, .335), (rad(.335) + .005, .338), (rad(.39) + .005, .39), (r0 + .006, HALF),
                (r0 + .004, HALF + .012), (r0 - .004, HALF + .018), (r0 - .016, HALF + .014), (r0 - .028, HALF + .022), (0, HALF + .03)]
        spin("Head " + key, prof, hide, (0, 0, CZ), 56, (R(90 * s), 0, 0))
        first = None
        for row, a, turn in ((0, .357, 0), (1, .397, .5)):
            n = 34
            for i in range(n):
                t = (i + turn) * math.tau / n
                d = Vector((math.cos(t), 0, math.sin(t)))
                p = d * (rad(a) + .003) + Vector((0, -s * a, CZ))
                rot = d.to_track_quat('Z', 'Y').to_euler()
                if first is None:
                    first = spin("Tack", [(.0155, 0), (.012, .01), (0, .0138)], tack, p, 9, rot)
                else: again(first, p, rot)
    decal(bpy.data.materials["Cowhide paper front"], "head", (-.40, CZ - .40, .40, CZ + .40), "-Y")
    decal(bpy.data.materials["Cowhide paper back"], "headback", (-.40, CZ - .40, .40, CZ + .40), "Y")

    # ---- ring handles on each side
    for s in (-1, 1):
        x = s * (rad(0) + .004)
        spin("Boss", [(.062, 0), (.058, .007), (.03, .011), (.022, .024), (0, .027)], iron, (x - s * .006, 0, CZ + .06), 16, (0, R(90 * s), 0))
        pipe("Eye", arc((s * (rad(0) + .028), 0, CZ + .05), .019, 0, 360, 10, "XZ")[:-1], .007, iron, closed=True, sides=6)
        pipe("Ring", arc((s * (rad(0) + .036), 0, CZ - .037), .074, 0, 360, 24, "YZ")[:-1], .0135, iron, closed=True)

    # ---- the stand
    for y in (-FRAME, FRAME):
        rc = rad(FRAME) - .004
        curve = [(p.x, p.z) for p in arc((0, 0, CZ), rc, 312, 228, 16)]
        plate("Cradle board", [(-.42, .39), (.42, .39), (.42, .66), (.385, .70), (-.0 + curve[0][0] * 0 + .30, .70)] + curve +
              [(-.30, .70), (-.385, .70), (-.42, .66)], .07, oak["X"], (0, y, 0), bevel=.006)
        for s in (-1, 1):
            box("Leg", (.085, .085, .70), (s * .42, y, .045), oak["Z"], .008, (0, R(-10 * s), 0))
            box("Leg cap iron", (.092, .092, .028), (s * .3595, y, .728), iron, .004, (0, R(-10 * s), 0))
            front = y / abs(y)
            # iron strap and bolts where the cradle meets the leg
            box("Strap iron", (.13, .008, .05), (s * .385, y + front * .045, .555), iron, .002)
            for dx in (-.042, .036):
                spin("Bolt iron", [(.012, 0), (.010, .006), (0, .009)], tack, (s * .385 + dx, y + front * .048, .58), 8, (R(-90 * front), 0, 0))
        box("Cross rail", (.90, .055, .065), (0, y, .215), oak["X"], .006)
    for s in (-1, 1):
        box("Skid", (.11, .84, .07), (s * .48, 0, 0), oak["Y"], .022)
        for y in (-FRAME, FRAME):
            box("Foot band iron", (.10, .10, .035), (s * .472, y, .07), iron, .004)
        box("Side rail", (.05, .74, .075), (s * .444, 0, .235), oak["Y"], .006)
        for y in (-FRAME - .065, FRAME + .065):
            box("Wedge", (.075, .022, .11), (s * .444, y, .218), oak["Z"], .004, (0, R(s * 5), 0))

    # ---- shelf for the sticks, across the front
    top = .305
    box("Stick shelf", (.92, .165, .028), (0, -FRAME - .082, top - .028), oak["X"], .006)
    box("Shelf lip", (.92, .016, .024), (0, -FRAME - .157, top - .004), oak["X"], .004)
    stick = mat("Hinoki wood stick", "F6E2B8", "E6C892", "wood", "Z", wear=.3)
    red = fabric("Red grip cloth", "B4322C", "weave", .7)
    for k, (cx, cy, yaw) in enumerate(((.15, -.402, 2), (.19, -.33, -4))):
        axis = Vector((math.cos(R(yaw)), math.sin(R(yaw)), 0))
        start = Vector((cx, cy, top + .023)) - axis * .245
        rot = (0, R(90), R(yaw))
        spin("Bachi", [(.0, 0), (.019, .003), (.0235, .015), (.023, .15), (.019, .45), (.017, .48), (.011, .49), (0, .491)], stick, start, 14, rot)
        spin("Grip", [(.0245, .03), (.0262, .036), (.0252, .128), (.0235, .134)], red, start, 14, rot)

    # ---- name board on the front cradle
    box("Board back oak wood", (.42, .018, .137), (0, -FRAME - .042, .405), oak["X"], .004)
    box("Board", (.392, .003, .11), (0, -FRAME - .052, .4185), pic("board", made="wood"), .0005)
    for x in (-.198, .198):
        spin("Nail iron", [(.008, 0), (.006, .004), (0, .006)], tack, (x, -FRAME - .051, .474), 8, (R(90), 0, 0))

    # ---- tenugui thrown over the shelf
    path = [(-.53, .055), (-.527, .17), (-.52, .28), (-.514, .325), (-.493, .337), (-.42, .318), (-.36, .312), (-.342, .307), (-.335, .26), (-.332, .20)]
    run = [0]
    for a, b in zip(path, path[1:]): run.append(run[-1] + math.dist(a, b))
    def towel(u, v):
        s = v * run[-1]
        i = next((i for i in range(len(path) - 1) if s <= run[i + 1] + 1e-9), len(path) - 2)
        k = (s - run[i]) / (run[i + 1] - run[i])
        y, z = (path[i][j] + (path[i + 1][j] - path[i][j]) * k for j in (0, 1))
        hang = max(0, (.31 - z) / .25) if y < -.47 else 0
        x = -.235 + (u - .5) * .19 * (1 - .06 * math.sin(v * 9)) + .014 * hang
        fold = math.sin(u * math.tau * 1.6 + 1) * .011 * hang
        if y > -.47 and z > .29: z += .0035 * math.sin(u * 11)
        return (x, y - fold - (.006 if y < -.47 else 0), z + .02 * hang * (u - .5))
    patch("Towel", towel, 14, 30, uvpic("towel", "cloth"), gap=.0015)
