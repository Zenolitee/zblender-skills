"""Everything a recipe needs: `from kit import *`. Runs inside Blender. Metres, Z up, the front faces -Y, the floor is z = 0.
Shapes and plain materials come from library.py and surfaces.py beside this file; added here: fabric, prints on curved
surfaces, fuzz, stitches and puffed shapes."""
import os, sys, math, random
import bpy, bmesh
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import library as L, surfaces as T
from library import mat, box, spin, pipe, plate, sheet, again, arc, rounded, put, mesh, rgb
from surfaces import surf, scan, blob, flat, cloth, wool, wood, cedar, steel, paint, stone, concrete, leaf, bloom, bunch
R = math.radians
TILE = {"pile": .060, "fleece": .050, "felt": .035, "weave": .016}
STRENGTH = {"pile": .46, "fleece": .36, "felt": .22, "weave": .5}


def _node(t, kind, **settings):
    n = t.nodes.new(kind)
    for k, v in settings.items(): setattr(n, k, v)
    return n


def _math(t, op, a, b=None):
    n = _node(t, "ShaderNodeMath", operation=op)
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: t.links.new(v, n.inputs[i])
    return n.outputs[0]


def _finish(m):
    """The input of the shared last step (corner shade, worn edges)."""
    return next(n for n in m.node_tree.nodes if n.type == 'GROUP' and n.node_tree.name == "Finish").inputs[0]


def fabric(name, colour, kind="pile", amount=1.0, scale=1.0, mottle=.4, low=None, high=None, shine=0.0):
    """Cloth you can tell apart. kind: pile (short fur, hangs down), fleece (curly, terry), felt (matted), weave (satin, ribbon).
    scale: 2 doubles the fibre size. mottle: broad light and dark. low, high: colours of the parts facing down and up. shine: a glint (satin)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, colour, colour, 'cloth', wear=0); t = m.node_tree
    co = _node(t, "ShaderNodeTexCoord"); c = L.mix(t, 'MIX', 0, rgb(colour), rgb(colour))
    if low or high:
        s = _node(t, "ShaderNodeSeparateXYZ"); t.links.new(co.outputs["Normal"], s.inputs[0])
        c = L.mix(t, 'MIX', L.ramp(t, s.outputs[2], -.6, .7), rgb(low or colour), rgb(high or colour))
    if shine:
        d = _node(t, "ShaderNodeVectorMath", operation='DOT_PRODUCT'); t.links.new(co.outputs["Normal"], d.inputs[0]); d.inputs[1].default_value = Vector((-.35, -.7, .62)).normalized()
        c = L.mix(t, 'MIX', _math(t, 'MULTIPLY', L.ramp(t, d.outputs["Value"], .86, .99), shine), c, (1, .97, .9, 1))
    mv = _node(t, "ShaderNodeMapping"); mv.inputs["Scale"].default_value = [1 / (TILE[kind] * scale)] * 3; t.links.new(co.outputs["Object"], mv.inputs[0])
    im = _node(t, "ShaderNodeTexImage", projection='BOX', projection_blend=.3); im.image = T.image(os.path.join(SKILL, "fibres", kind + ".png"))
    im.image.colorspace_settings.name = 'Non-Color'; t.links.new(mv.outputs[0], im.inputs[0])
    k = STRENGTH[kind] * amount * L.STYLE["grain"]; mottle *= L.STYLE["grain"]; f = _math(t, 'ADD', 1 - k, _math(t, 'MULTIPLY', im.outputs[0], 2 * k))
    n = _node(t, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 60; t.links.new(co.outputs["Object"], n.inputs["Vector"])
    f = _math(t, 'MULTIPLY', f, _math(t, 'ADD', 1 - mottle / 2, _math(t, 'MULTIPLY', n.outputs[0], mottle)))
    v = _node(t, "ShaderNodeVectorMath", operation='SCALE'); t.links.new(c, v.inputs[0]); t.links.new(f, v.inputs["Scale"])
    t.links.new(v.outputs[0], _finish(m)); return m


def plastic(name, colour, dark=None, scuffs=.5):
    """Smooth moulded plastic, enamel or lacquer: a quiet fade from top to foot and a few fine scratches, no speckle. Put the substance in the name."""
    m = bpy.data.materials.get(name)
    if m: return m
    c0 = rgb(colour); m = mat(name, colour, dark or "%02X%02X%02X" % tuple(int(int(colour[i:i + 2], 16) * .94) for i in (0, 2, 4)), wear=.25); t = m.node_tree; goal = _finish(m); c = goal.links[0].from_socket
    co = _node(t, "ShaderNodeTexCoord"); mv = _node(t, "ShaderNodeMapping"); mv.inputs["Scale"].default_value = (9, 9, 160); mv.inputs["Rotation"].default_value = (.35, .5, 0); t.links.new(co.outputs["Object"], mv.inputs[0])
    n = _node(t, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2; t.links.new(mv.outputs[0], n.inputs["Vector"])
    c = L.mix(t, 'SCREEN', _math(t, 'MULTIPLY', L.ramp(t, n.outputs[0], .67, .74), .3 * scuffs * L.STYLE["grain"]), c, (.7, .7, .68, 1))
    g = _node(t, "ShaderNodeSeparateXYZ"); t.links.new(co.outputs["Normal"], g.inputs[0])
    t.links.new(L.mix(t, 'MULTIPLY', L.ramp(t, g.outputs[2], .3, -.9), c, (.8, .8, .87, 1)), goal); return m


def glaze(name, colour, pool, thin=None, size=.3):
    """Fired pottery glaze: glossy, darker where it ran and pooled, paler where it is thin. size: height of the piece in metres. Never use wood or bark streaks for this."""
    m = bpy.data.materials.get(name)
    if m: return m
    name = name if "glaze" in name.lower() else name + " glaze"; m = mat(name, colour, colour, wear=.2); t = m.node_tree; goal = _finish(m)
    co = _node(t, "ShaderNodeNewGeometry"); c = rgb(colour)
    def cloud(xy, z, detail):
        mv = _node(t, "ShaderNodeMapping"); mv.inputs["Scale"].default_value = (xy / size, xy / size, z / size); t.links.new(co.outputs["Position"], mv.inputs[0])
        n = _node(t, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1; n.inputs["Detail"].default_value = detail; t.links.new(mv.outputs[0], n.inputs["Vector"]); return L.grainy(t, n.outputs[0])
    if thin: c = L.mix(t, 'MIX', _math(t, 'MULTIPLY', L.ramp(t, cloud(1.6, 1.2, 0), .4, .75), .7), c, rgb(thin))
    c = L.mix(t, 'MIX', _math(t, 'MULTIPLY', L.ramp(t, cloud(7, .5, 0), .35, .85), .7), c, rgb(pool))  # wide soft runs, no spots
    s = _node(t, "ShaderNodeSeparateXYZ"); t.links.new(co.outputs["Normal"], s.inputs[0])
    t.links.new(L.mix(t, 'MIX', _math(t, 'MULTIPLY', L.ramp(t, s.outputs[2], 0, -.8), .8), c, rgb(pool)), goal); return m


def drop(o, unseen):
    """Deletes faces nobody can see: unseen(point, normal) -> True, in the finished prop's metres. Saves triangles and texture. Call it last on that part."""
    deps = bpy.context.evaluated_depsgraph_get(); d = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
    w = o.matrix_world.copy(); n3 = w.to_3x3(); bm = bmesh.new(); bm.from_mesh(d)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if unseen(w @ f.calc_center_median(), (n3 @ f.normal).normalized())], context='FACES'); bm.to_mesh(d); bm.free()
    if o.type == 'MESH': o.modifiers.clear(); o.data = d; return o
    n = bpy.data.objects.new(o.name, d); bpy.context.scene.collection.children[0].objects.link(n); n.matrix_world = w; bpy.data.objects.remove(o); return n


def clay(name, colour, speck="5A4632"):
    """Bare fired clay, terracotta, stoneware: matt and even, with fine grit and faint turning rings. Never use wood for it."""
    name = name if "clay" in name.lower() else name + " clay"; m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, colour, colour, wear=.2); t = m.node_tree; goal = _finish(m); c = rgb(colour); co = _node(t, "ShaderNodeNewGeometry")
    def noise(scale, xyz, detail):
        mv = _node(t, "ShaderNodeMapping"); mv.inputs["Scale"].default_value = xyz; t.links.new(co.outputs["Position"], mv.inputs[0])
        n = _node(t, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; t.links.new(mv.outputs[0], n.inputs["Vector"]); return L.grainy(t, n.outputs[0])
    c = L.mix(t, 'MULTIPLY', L.ramp(t, noise(8, (1, 1, 1), 3), .35, .7), c, (.82, .8, .8, 1))
    c = L.mix(t, 'MULTIPLY', _math(t, 'MULTIPLY', L.ramp(t, noise(1, (2, 2, 190), 0), .45, .62), .5), c, (.8, .78, .78, 1))
    t.links.new(L.mix(t, 'MIX', _math(t, 'MULTIPLY', L.ramp(t, noise(330, (1, 1, 1), 1), .63, .7), .7), c, rgb(speck)), goal); return m


def uvpic(file, made="leaf"):
    """A picture laid over a `patch`, whichever way it bends: leaf veins, petals, feathers, a fan, a flag."""
    name = f"Patch {made} {file}"; m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, "808080", wear=0); m["made"] = made; t = m.node_tree; uv = _node(t, "ShaderNodeUVMap"); uv.uv_map = "Src"
    im = _node(t, "ShaderNodeTexImage"); im.image = T.image(os.path.join(T.ART, file + ".png")); t.links.new(uv.outputs[0], im.inputs[0]); t.links.new(im.outputs[0], _finish(m)); return m


def patch(name, fn, nu, nv, m, back=None, gap=.0003):
    """A thin skin seen from both sides: fn(u, v) -> point, u across 0..1, v along 0..1. back: another material for the far side. 4 * nu * nv triangles."""
    q = [Vector(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]; w = nu + 1
    f = [a for j in range(nv) for i in range(nu) for k in (j * w + i,) for a in ((k, k + 1, k + w + 1), (k, k + w + 1, k + w))]  # same cut on both sides, or they poke through each other
    d = bpy.data.meshes.new(name); d.from_pydata(q, [], f); d.update(); n = [Vector(v.normal) for v in d.vertices]; out = []
    for far in (0, 1):
        d = bpy.data.meshes.new(name); d.from_pydata([p - k * gap * far for p, k in zip(q, n)], [], [a[::-1] for a in f] if far else f); uv = d.uv_layers.new(name="Src")
        for l in d.loops: uv.data[l.index].uv = (l.vertex_index % w / nu, l.vertex_index // w / nv)
        for p in d.polygons: p.use_smooth = True
        out.append(L.put(name + (" back" if far else ""), d, back if far and back else m))
    return out


def blade(at, direction, length, wide, m, droop=.4, fold=.25, back=None, nu=4, nv=7):
    """A leaf seen from both sides, rounded with a pointed tip, folded along the middle, bending down. m: uvpic of a leaf drawn tip up, or any plain material."""
    a = Vector(at); d = Vector(direction).normalized(); s = d.cross(Vector((0, 0, 1))); s = s.normalized() if s.length > .01 else Vector((1, 0, 0)); up_ = s.cross(d)
    def fn(u, v): h = wide * math.sin(math.pi * min(1, .04 + .96 * v) ** .8) ** .75 * (u - .5); return a + d * length * v + s * h + up_ * abs(h) * fold * 2 - Vector((0, 0, droop * length * v * v))
    return patch("Leaf", fn, nu, nv, m, back)


def petals(at, facing, r, m, n=5, cup=.35, gap=.35, turn=0, back=None):
    """One flower of n round petals seen from both sides. facing: where it looks; cup: how far the petals rise; gap: how deep the notch between them. m: a uvpic of ONE petal drawn root down, or a plain material."""
    c = Vector(at); z = Vector(facing).normalized(); x = z.orthogonal().normalized(); y = z.cross(x); out = []
    for i in range(n):
        a = turn + i * math.tau / n; d = x * math.cos(a) + y * math.sin(a); s = y * math.cos(a) - x * math.sin(a); lift = .0006 * (i % 2)
        def fn(u, v): h = math.tan(math.pi / n) * r * (1.25 - gap * .5) * math.sin(math.pi * (.08 + .84 * v) ** .75); return c + d * r * (.04 + .96 * v * (1 - .22 * (2 * u - 1) ** 2 * v)) + s * h * (u - .5) * 2 * .8 + z * (r * cup * v ** 1.6 + r * .12 * (2 * u - 1) ** 2 * v + lift)
        out += patch("Petal", fn, 2, 3, m, back)
    return out


def clear(name, colour, low, high):
    """Looks lit from inside without being see-through: ice, jelly, candy, thick glass, gems. low: colour of the hollows, high: colour of the top faces."""
    return fabric(name if any(w in name.lower() for w in ("glass", "glaze")) else name + " glass", colour, "weave", 0, 1, .18, low, high, .8)


def tub(name, rings, m, at=(0, 0, 0), rot=(0, 0, 0), bevel=.003):
    """A rounded-rectangle vessel or body from a stack of (width, depth, corner radius, z). Go up the outside, over the rim and down the inside for a box, bin, sink or basket; just upwards for a solid."""
    bm = bmesh.new(); vs = []
    for w, d, r, z in rings:
        r = min(r, w / 2 - 1e-4, d / 2 - 1e-4); vs.append([bm.verts.new((sx * (w / 2 - r) + math.cos(a) * r, sy * (d / 2 - r) + math.sin(a) * r, z)) for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for a in (math.pi / 2 * (q + k / 5) for k in range(6))])
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1]); return put(name, mesh(name, bm), m, at, rot, bevel, 2)


def pic(file, across="XZ", flip=False, made="paper"):
    """A print on the front (XZ), top (XY), side (YZ) or all round (ROUND) of a part; its other sides stay plain. flip: read from the back, for a print on the far side.
    made: the substance under it: paper, cloth, wood, plastic, enamel, steel ..."""
    name = f"Print {made} {file} {across} {flip}"; m = bpy.data.materials.get(name)
    if m: return m
    m = T.pic(file, across, flip).copy(); m.name = name; t = m.node_tree
    if made != "paper": m["made"] = made
    if across in ("XZ", "XY"):  # no mirrored writing on the back
        goal = _finish(m); c = goal.links[0].from_socket; co = _node(t, "ShaderNodeTexCoord"); s = _node(t, "ShaderNodeSeparateXYZ"); t.links.new(co.outputs["Normal"], s.inputs[0])
        front = _math(t, 'MULTIPLY', s.outputs[1 if across == "XZ" else 2], (1 if flip else -1) if across == "XZ" else 1)
        im = next(n for n in t.nodes if n.type == 'TEX_IMAGE').image; import numpy as np; px = np.empty(len(im.pixels), 'f'); im.pixels.foreach_get(px); edge = np.median(px.reshape(im.size[1], im.size[0], 4)[::9, 3], 0)
        plain = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in map(float, edge[:3])] + [1]
        t.links.new(L.mix(t, 'MIX', _math(t, 'GREATER_THAN', front, .1), plain, c), goal)
    return m


def decal(m, picture, area, side='-Y', soft=.35):
    """Lays a transparent PNG from the art folder over material m, seen straight from one side: a face, a patch, a logo, wear.
    area: (left, bottom, right, top) in the prop's metres (where it is on the finished prop), as the viewer sees it. side: -Y front, Y back, X, -X, Z top."""
    t = m.node_tree; goal = _finish(m); c = goal.links[0].from_socket
    co = _node(t, "ShaderNodeNewGeometry"); p, n = (_node(t, "ShaderNodeSeparateXYZ") for _ in range(2))
    t.links.new(co.outputs["Position"], p.inputs[0]); t.links.new(co.outputs["Normal"], n.inputs[0])
    axis = 'XYZ'.index(side[-1]); sign = -1 if side[0] == '-' else 1
    u, us, v = {'-Y': (0, 1, 2), 'Y': (0, -1, 2), 'X': (1, 1, 2), '-X': (1, -1, 2), 'Z': (0, 1, 1), '-Z': (0, -1, 1)}[side]
    x0, z0, x1, z1 = area; uv = _node(t, "ShaderNodeCombineXYZ")
    t.links.new(_math(t, 'DIVIDE', _math(t, 'SUBTRACT', _math(t, 'MULTIPLY', p.outputs[u], us), x0), x1 - x0), uv.inputs[0])
    t.links.new(_math(t, 'DIVIDE', _math(t, 'SUBTRACT', p.outputs[v], z0), z1 - z0), uv.inputs[1])
    im = _node(t, "ShaderNodeTexImage", extension='CLIP'); im.image = T.image(os.path.join(T.ART, picture + ".png")); t.links.new(uv.outputs[0], im.inputs[0])
    facing = L.ramp(t, _math(t, 'MULTIPLY', n.outputs[axis], sign), soft - .2, soft + .1)
    t.links.new(L.mix(t, 'MIX', _math(t, 'MULTIPLY', im.outputs["Alpha"], facing), c, im.outputs["Color"]), goal); return m


def skin(o):
    """The finished surface of o, to lay things on with onto()."""
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); d = e.to_mesh()
    tree = BVHTree.FromPolygons([o.matrix_world @ v.co for v in d.vertices], [p.vertices[:] for p in d.polygons]); e.to_mesh_clear(); return tree


def onto(tree, p, direction=(0, 1, 0), lift=0.0):
    """Where a thing thrown from p along direction lands: (point, outward normal). Raises if it misses, so nothing floats."""
    d = Vector(direction).normalized(); hit, n = tree.ray_cast(Vector(p), d)[:2]
    if hit is None: raise ValueError(f"onto: nothing there from {tuple(p)} towards {tuple(direction)}")
    if n.dot(d) > 0: n = -n
    return hit + n * lift, n


def button(name, tree, p, w, h, high, m, direction=(0, 1, 0), steps=18):
    """A low dome sitting on the surface: eyes, noses, buttons, rivets, studs. w, h: full width and height; high: how far it stands out."""
    steps = L.fewer(steps, 6)
    c, n = onto(tree, p, direction); bm = bmesh.new(); rings = []
    for k in range(5):
        a = k / 5 * math.pi / 2; rings.append([bm.verts.new((math.cos(i / steps * math.tau) * w / 2 * math.cos(a), math.sin(i / steps * math.tau) * h / 2 * math.cos(a), high * math.sin(a))) for i in range(steps)])
    top = bm.verts.new((0, 0, high))
    for a, b in zip(rings, rings[1:]):
        for i in range(steps): bm.faces.new((a[i], a[(i + 1) % steps], b[(i + 1) % steps], b[i]))
    for i in range(steps): bm.faces.new((rings[-1][i], rings[-1][(i + 1) % steps], top))
    return put(name, mesh(name, bm), m, c - n * high * .15, n.to_track_quat('Z', 'Y').to_euler())


def stitches(tree, pts, m, direction=(0, 1, 0), dash=.004, gap=.003, r=.0005, closed=False):
    """Thread along a path over the surface, one short piece per stitch."""
    pts = [Vector(p) for p in pts] + ([Vector(pts[0])] if closed else []); run = [0]
    for a, b in zip(pts, pts[1:]): run.append(run[-1] + (b - a).length)
    def at(s):
        for i in range(len(pts) - 1):
            if s <= run[i + 1]: return pts[i].lerp(pts[i + 1], (s - run[i]) / max(1e-9, run[i + 1] - run[i]))
        return pts[-1]
    s = 0
    while s + dash * .5 < run[-1]:
        q = [onto(tree, at(min(run[-1], s + dash * k / 2)), direction, r * (.9 if k == 1 else -.2))[0] for k in range(3)]
        pipe("Stitch", q, r, m, sides=5); s += dash + gap


def pillow(name, outline, thick, m, at=(0, 0, 0), rot=(0, 0, 0), rings=4):
    """A stuffed or puffed shape from a flat outline of (x, z) points: bows, cushions, petals, patches. Draw the outline round its middle."""
    for _ in range(2 if len(outline) < 16 else 0):  # round the corners
        outline = [tuple(p[k] * (1 - f) + q[k] * f for k in (0, 1)) for p, q in zip(outline, outline[1:] + outline[:1]) for f in (.2, .8)]
    bm = bmesh.new(); n = len(outline); mx, mz = (sum(p[k] for p in outline) / n for k in (0, 1)); edge = [bm.verts.new((x, 0, z)) for x, z in outline]
    for side in (-1, 1):
        last = edge
        for k in range(1, rings + 1):
            f = 1 - k / (rings + 1); y = side * thick / 2 * math.sqrt(1 - f * f)
            ring = [bm.verts.new((mx + (x - mx) * f, y, mz + (z - mz) * f)) for x, z in outline]
            for i in range(n): bm.faces.new((last[i], last[(i + 1) % n], ring[(i + 1) % n], ring[i]))
            last = ring
        mid = bm.verts.new((mx, side * thick / 2, mz))
        for i in range(n): bm.faces.new((last[i], last[(i + 1) % n], mid))
    return put(name, mesh(name, bm), m, at, rot)


def up(o):
    """A sheet of paper, a slice or a page lies face up, whichever way it was drawn."""
    if sum(p.normal.z * p.area for p in o.data.polygons) < 0: o.data.flip_normals()
    return o


def fuzz(o, tufts=1800, length=.0014, skip=None, seed=1):
    """A soft broken outline for fur and fleece: short points drawn out of the skin itself. Call it last on that part.
    skip(point, normal) -> True keeps a place clean (faces, pads, under ribbons). length: metres, about 1 % of the object's height."""
    deps = bpy.context.evaluated_depsgraph_get(); d = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps); o.modifiers.clear(); o.data = d
    tufts = round(tufts * L.STYLE["detail"] ** 2); r = random.Random(seed); bm = bmesh.new(); bm.from_mesh(d); bm.normal_update(); off = bm.verts.layers.float_vector.new("tuft")
    faces = [f for f in bm.faces if not (skip and skip(f.calc_center_median(), f.normal))]; r.shuffle(faces)
    for f in faces[:tufts]:
        n = f.normal.copy(); mid = f.calc_center_median(); reach = min(length, math.sqrt(f.calc_area()) * 1.3); down = Vector((0, 0, -1)) + n * n.z
        tip = bmesh.ops.poke(bm, faces=[f])["verts"][0]; tip.co = mid + n * reach * r.uniform(.5, 1) + down * reach * r.uniform(.5, 1.1); tip[off] = tip.co - mid
    bm.to_mesh(d); bm.free(); d.polygons.foreach_set("use_smooth", [not L.STYLE["flat"]] * len(d.polygons)); return o


# Unwrap fuzzy skins with the tufts pressed flat, or every tuft becomes a scrap of its own and wastes the picture.
class _Through:
    def __init__(self, real, **swap): self.real = real; self.__dict__.update(swap)
    def __getattr__(self, k): return getattr(self.real, k)


def _press(sign):
    for o in bpy.context.objects_in_mode:
        bm = bmesh.from_edit_mesh(o.data); off = bm.verts.layers.float_vector.get("tuft")
        if off:
            for v in bm.verts: v.co += sign * v[off]
            bm.normal_update(); bmesh.update_edit_mesh(o.data)


def _project(**kw): _press(-1); bpy.ops.uv.smart_project(**kw)
def _pack(**kw):
    from bpy_extras.mesh_utils import mesh_linked_uv_islands
    bpy.ops.object.mode_set(mode='OBJECT'); n = sum(len(mesh_linked_uv_islands(o.data)) for o in bpy.context.selected_objects if o.type == 'MESH'); bpy.ops.object.mode_set(mode='EDIT')
    kw.update(margin=max(.0008, .005 * min(1, 120 / max(1, n))), margin_method='FRACTION' if n > 120 else 'SCALED', shape_method='CONCAVE'); bpy.ops.uv.pack_islands(**kw); _press(1)  # hundreds of leaves: a wide gap would eat the picture


L.bpy = _Through(bpy, ops=_Through(bpy.ops, uv=_Through(bpy.ops.uv, smart_project=_project, pack_islands=_pack)))
