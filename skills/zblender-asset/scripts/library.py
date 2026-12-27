# Materials, modelling tools and the bake that turns one .blend into an .fbx and its picture. Metres; fronts face -Y; the origin is on the floor.
import re
import bpy, bmesh, math, os, time, colorsys
import numpy as np
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = OUT = ""  # work folder and export folder, set by inside.py
STYLE = dict(wear=1, shade=1, shade_tint=None, floor=1, saturation=1, value=1, grain=1, bevel=1, detail=1, flat=False)  # inside.py fills it from style.json


def rgb(h): return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))] + [1]


# ---- Style ----

def tone(c):
    """The style's saturation and value, for colours that are not baked."""
    if STYLE["saturation"] == 1 and STYLE["value"] == 1: return c
    h, s, v = colorsys.rgb_to_hsv(*c[:3])
    return [*colorsys.hsv_to_rgb(h, min(1, s * STYLE["saturation"]), v * STYLE["value"]), c[3]]


def grainy(t, noise):
    """A noise value with its swing about the middle scaled by the style's grain."""
    g = STYLE["grain"]
    if g == 1: return noise
    n = t.nodes.new("ShaderNodeMath"); n.operation = 'MULTIPLY_ADD'; t.links.new(noise, n.inputs[0]); n.inputs[1].default_value, n.inputs[2].default_value = g, .5 - .5 * g
    return n.outputs[0]


def fewer(n, least):
    """Segment counts, scaled by the style's detail."""
    return n if STYLE["detail"] == 1 else max(least, round(n * STYLE["detail"]))


# ---- Materials ----

def mix(t, kind, fac, a, b):
    n = t.nodes.new("ShaderNodeMix"); n.data_type = 'RGBA'; n.blend_type = kind
    for k, v in ((0, fac), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n.outputs[2]


def ramp(t, value, lo, hi):
    n = t.nodes.new("ShaderNodeMapRange"); n.interpolation_type = 'SMOOTHSTEP'
    t.links.new(value, n.inputs[0]); n.inputs[1].default_value, n.inputs[2].default_value = lo, hi
    return n.outputs[0]


HAND = False  # small things people hold: finer wear, and no shade near the floor


def finish():
    """Shared by every material: soft shade in the corners, light worn edges, a little darker near the floor."""
    g = bpy.data.node_groups.get("Finish")
    if g: return g
    g = bpy.data.node_groups.new("Finish", 'ShaderNodeTree')
    g.interface.new_socket("Color", in_out='INPUT', socket_type='NodeSocketColor')
    g.interface.new_socket("Wear", in_out='INPUT', socket_type='NodeSocketFloat').default_value = .35
    g.interface.new_socket("Color", in_out='OUTPUT', socket_type='NodeSocketColor')
    i, o = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    geo, bev, dot = g.nodes.new("ShaderNodeNewGeometry"), g.nodes.new("ShaderNodeBevel"), g.nodes.new("ShaderNodeVectorMath")
    bev.inputs[0].default_value, bev.samples, dot.operation = .0015 if HAND else .007, 8, 'DOT_PRODUCT'
    g.links.new(geo.outputs["True Normal"], dot.inputs[0]); g.links.new(bev.outputs[0], dot.inputs[1])
    edge = ramp(g, dot.outputs["Value"], .995, .86)
    m = g.nodes.new("ShaderNodeMath"); m.operation = 'MULTIPLY'; g.links.new(edge, m.inputs[0]); g.links.new(i.outputs[1], m.inputs[1])
    worn = g.nodes.new("ShaderNodeMath"); worn.operation = 'MULTIPLY'; g.links.new(m.outputs[0], worn.inputs[0]); worn.inputs[1].default_value = STYLE["wear"]
    c = mix(g, 'SCREEN', worn.outputs[0], i.outputs[0], (.55, .5, .42, 1))
    tint = STYLE["shade_tint"] and rgb(STYLE["shade_tint"].lstrip("#"))[:3]
    toned = lambda colour, k: [max(0, 1 + (x - 1) * k) for x in colour] + [1]
    ao = g.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 16; ao.inputs["Distance"].default_value = .03 if HAND else .16
    dark = mix(g, 'MIX', ramp(g, ao.outputs["AO"], .12, .85), toned(tint or (.5, .36, .5), STYLE["shade"]), (1, 1, 1, 1))
    c = mix(g, 'MULTIPLY', 1, c, dark)
    xyz = g.nodes.new("ShaderNodeSeparateXYZ"); g.links.new(geo.outputs["Position"], xyz.inputs[0])
    c = mix(g, 'MULTIPLY', 1, c, mix(g, 'MIX', ramp(g, xyz.outputs[2], *((-9, -8) if HAND else (0, .7))), toned([1 - (1 - x) * .35 for x in tint] if tint else (.84, .79, .87), STYLE["floor"]), (1, 1, 1, 1)))
    if STYLE["saturation"] != 1 or STYLE["value"] != 1:
        h = g.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value, h.inputs["Value"].default_value = STYLE["saturation"], STYLE["value"]
        g.links.new(c, h.inputs["Color"]); c = h.outputs[0]
    g.links.new(c, o.inputs[0])
    return g


def mat(name, colour, dark=None, look='plain', axis='X', wear=.35):
    """look: plain, wood (grain along axis), cloth, chalk, glow (lights up at night), pane (see-through)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    m["look"], m["colour"], m.diffuse_color = look, colour, rgb(colour)
    t = m.node_tree; out = t.nodes["Principled BSDF"]
    out.inputs["Roughness"].default_value = .55
    a, b = rgb(colour), rgb(dark or colour)
    if look in ('glow', 'pane'):
        a = tone(a)
        out.inputs["Base Color"].default_value = a
        if look == 'glow': out.inputs["Emission Color"].default_value = a; out.inputs["Emission Strength"].default_value = .8
        else: out.inputs["Alpha"].default_value = .18; out.inputs["Roughness"].default_value = .05
        return m
    tex, info, add, move = (t.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeObjectInfo", "ShaderNodeVectorMath", "ShaderNodeMapping"))
    t.links.new(info.outputs["Random"], add.inputs[1]); add.operation = 'MULTIPLY_ADD'; add.inputs[0].default_value = (1, 1, 1)  # every plank gets its own grain
    t.links.new(tex.outputs["Object"], add.inputs[2]); t.links.new(add.outputs[0], move.inputs[0])
    def noise(size, scale, detail=3, warp=0):
        mv = t.nodes.new("ShaderNodeMapping"); t.links.new(add.outputs[0], mv.inputs[0]); mv.inputs["Scale"].default_value = size
        n = t.nodes.new("ShaderNodeTexNoise"); t.links.new(mv.outputs[0], n.inputs["Vector"])
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = scale, detail, warp
        return grainy(t, n.outputs[0])
    if look == 'wood':
        long = lambda l, w: tuple(l if k == axis else w for k in "XYZ")
        c = mix(t, 'MIX', ramp(t, noise(long(1.1, 14), 1.6, 2, .9), .3, .68), a, b)
        c = mix(t, 'MULTIPLY', ramp(t, noise(long(3, 120), 1.5, 2), .52, .75), c, (.8, .7, .64, 1))      # fine pores
        c = mix(t, 'MIX', ramp(t, noise((3, 3, 3), 1, 1), .45, .75), c, mix(t, 'SCREEN', .25, c, (.5, .4, .25, 1)))
    elif look == 'cloth':
        c = mix(t, 'MIX', ramp(t, noise((1, 1, 1), 7, 2), .35, .65), a, b)
        c = mix(t, 'MULTIPLY', ramp(t, noise((1, 1, 1), 260, 1), .45, .7), c, (.86, .84, .88, 1))
    elif look == 'chalk':  # a wiped blackboard
        c = mix(t, 'MIX', ramp(t, noise((.5, 1, 2.2), 2.2, 4, 1.4), .48, .8), a, b)
        c = mix(t, 'SCREEN', ramp(t, noise((1, 1, 9), 2, 3, .5), .56, .85), c, (.06, .075, .07, 1))
    else:
        c = mix(t, 'MIX', ramp(t, noise((1, 1, 1), 3.2, 2), .42, .62), a, b if dark else [x * .93 for x in a[:3]] + [1])
    f = t.nodes.new("ShaderNodeGroup"); f.node_tree = finish(); f.inputs[1].default_value = wear
    t.links.new(c, f.inputs[0]); t.links.new(f.outputs[0], out.inputs["Base Color"])
    return m


# ---- Modelling tools. Everything stays editable: curves are curves, bevels are modifiers. ----

def put(name, data, material, at=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, seg=2, subdiv=0, thick=0.0):
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.children[0].objects.link(o)
    o.location, o.rotation_euler = at, rot
    data.materials.append(material)
    if isinstance(data, bpy.types.Mesh):
        data.polygons.foreach_set("use_smooth", [not STYLE["flat"]] * len(data.polygons))
        if thick: s = o.modifiers.new("Thickness", 'SOLIDIFY'); s.thickness = thick; s.offset = 0
        if bevel: b = o.modifiers.new("Bevel", 'BEVEL'); b.width, b.segments, b.limit_method, b.angle_limit = bevel * STYLE["bevel"], seg if STYLE["detail"] >= 1 else 1, 'ANGLE', math.radians(40)
        if subdiv and STYLE["detail"] >= .75: s = o.modifiers.new("Smooth", 'SUBSURF'); s.levels = s.render_levels = subdiv
        else: data.set_sharp_from_angle(angle=math.radians(42))
        if not STYLE["flat"]: w = o.modifiers.new("Normals", 'WEIGHTED_NORMAL'); w.keep_sharp = True
    return o


def mesh(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    d = bpy.data.meshes.new(name); bm.to_mesh(d); bm.free()
    return d


def box(name, size, at, material, bevel=.004, rot=(0, 0, 0), seg=2, **k):
    """at is the middle of the underside."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*size, 1)))
    return put(name, mesh(name, bm), material, Vector(at) + Vector((0, 0, size[2] / 2)), rot, min(bevel, min(size) * .45), seg, **k)


def spin(name, profile, material, at=(0, 0, 0), steps=24, rot=(0, 0, 0), bevel=0.0, scale=None):
    """Turned on a lathe: (radius, height) pairs from bottom to top."""
    steps = fewer(steps, 6)
    bm, rings = bmesh.new(), []
    for r, z in profile: rings.append([bm.verts.new((math.cos(i / steps * math.tau) * r, math.sin(i / steps * math.tau) * r, z)) for i in range(steps)] if r > .0005 else [bm.verts.new((0, 0, z))])
    for a, b in zip(rings, rings[1:]):
        for i in range(steps):
            q = [a[i % len(a)], a[(i + 1) % len(a)], b[(i + 1) % len(b)], b[i % len(b)]]
            q = [v for k, v in enumerate(q) if v not in q[:k]]
            if len(q) > 2: bm.faces.new(q)
    if (Vector(profile[0]) - Vector(profile[-1])).length < 1e-6: bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)  # a ring: closed profile, no lids
    else:
        for r in (rings[0], rings[-1]):
            if len(r) > 1: bm.faces.new(r)
    o = put(name, mesh(name, bm), material, at, rot, bevel)
    if scale: o.scale = scale
    return o


def rounded(pts, r, n=4):
    n = fewer(n, 1)
    pts = [Vector(p) for p in pts]; out = [pts[0]]
    for a, p, b in zip(pts, pts[1:], pts[2:]):
        da, db = a - p, b - p
        t = min(r, da.length * .48, db.length * .48)
        p0, p1 = p + da.normalized() * t, p + db.normalized() * t
        out += [p0.lerp(p, i / n).lerp(p.lerp(p1, i / n), i / n) for i in range(n + 1)]
    return out + [pts[-1]]


def arc(c, r, a0, a1, n=12, plane='XZ', r2=None):
    """Points on a circle, degrees."""
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); x, y = math.cos(a) * r, math.sin(a) * (r2 or r)
        out.append(Vector(c) + Vector({'XZ': (x, 0, y), 'YZ': (0, x, y), 'XY': (x, y, 0)}[plane]))
    return out


def pipe(name, pts, r, material, bend=0.0, closed=False, taper=None, sides=8, at=(0, 0, 0), rot=(0, 0, 0)):
    """A bent tube. bend rounds the corners, taper is a radius factor for each point given."""
    sides = fewer(sides, 3)
    if bend: pts = rounded(pts, bend)
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'
    c.bevel_depth, c.bevel_resolution, c.use_fill_caps = r, max(0, sides // 4 - 1), True
    s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = closed
    for i, p in enumerate(pts):
        s.points[i].co = (*p, 1)
        if taper: k = i / (len(pts) - 1) * (len(taper) - 1); j = min(int(k), len(taper) - 2); s.points[i].radius = taper[j] + (taper[j + 1] - taper[j]) * (k - j)
    return put(name, c, material, at, rot)


def plate(name, outline, thick, material, at=(0, 0, 0), rot=(0, 0, 0), bevel=.003, holes=()):
    """A flat shape cut from a sheet, drawn in x and z (as seen from the front), thick along y."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'
    c.extrude = max(.0002, thick / 2 - min(bevel * STYLE["bevel"], thick * .45)); c.bevel_depth, c.bevel_resolution = min(bevel * STYLE["bevel"], thick * .45), int(STYLE["detail"] >= 1)
    for ring in (outline, *holes):
        s = c.splines.new('POLY'); s.points.add(len(ring) - 1); s.use_cyclic_u = True
        for i, p in enumerate(ring): s.points[i].co = (p[0], p[1], 0, 1)
    return put(name, c, material, at, (rot[0] + math.pi / 2, rot[1], rot[2]))


def sheet(name, fn, nu, nv, thick, material, at=(0, 0, 0), rot=(0, 0, 0), subdiv=1):
    """A bent board or cushion: fn(u, v) gives a point, u and v from 0 to 1."""
    bm = bmesh.new()
    g = [[bm.verts.new(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    return put(name, mesh(name, bm), material, at, rot, subdiv=subdiv, thick=thick)


def words(text, size, material, at, rot=(math.pi / 2, 0, 0), deep=.001):
    """Lettering, centred, readable from the front."""
    c = bpy.data.curves.new(text, 'FONT'); c.body, c.size, c.extrude, c.align_x, c.align_y, c.resolution_u = text, size, deep, 'CENTER', 'CENTER', 2
    return put("Text " + text, c, material, at, rot)


def letters(text, size, material, at, rot=(math.pi / 2, 0, 0)):
    """Small print that stays crisp: flat bold glyphs that are never baked. Export sets them just clear of the board and gives them their own vertex-coloured part, Ink."""
    o = words(text, size, material, at, rot, 0)
    o.data.resolution_u, o["ink"] = 4, True
    bold = next((p for p in ("C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if os.path.exists(p)), None)
    if bold: o.data.font = bpy.data.fonts.load(bold, check_existing=True)  # else Blender's own
    return o


def settle(ink, others):
    """Puts each piece of print 1.2 mm in front of the highest thing under it, so nothing swallows it."""
    from mathutils.bvhtree import BVHTree
    pts, faces = [], []
    for o in others:
        k = len(pts); pts += [o.matrix_world @ v.co for v in o.data.vertices]; faces += [[k + i for i in p.vertices] for p in o.data.polygons]
    board = BVHTree.FromPolygons(pts, faces)
    for o in ink:
        out = (o.matrix_world.to_3x3() @ o.data.polygons[0].normal).normalized()
        high = []
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            hit = board.ray_cast(p + out * .012, -out, .03)[0]
            if hit: high.append((hit - p).dot(out))
        if high: o.matrix_world = Matrix.Translation(out * (max(high) + .0012)) @ o.matrix_world


def again(o, at=None, rot=None, scale=None):
    """A linked copy: edit one and they all change."""
    c = o.copy(); bpy.context.scene.collection.children[0].objects.link(c)
    if at is not None: c.location = at
    if rot is not None: c.rotation_euler = rot
    if scale is not None: c.scale = scale
    return c


# ---- Files ----

def fresh(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c


def cycles(samples):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples
    p = bpy.context.preferences.addons["cycles"].preferences
    try:
        p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
        s.cycles.device = 'GPU'
    except TypeError: pass  # no such card: the processor does it, more slowly
    return s


# What a spot is made of goes into the baked picture's alpha; asset.py splits it into the metallic and roughness maps.
MADE_OF = (("metal", .85, r"chrome|brass|steel|stainless|galvani|silver|gold\b|metal|alumin|iron|tread|hinge|zip|buckle"),
           ("rough", .25, r"soil|cork|stone|concrete|mortar|shingle|brick|slate|plaster|paper|page|cardboard|foam|terracotta|asphalt|clay|leaf|leaves|petal|moss|grass|bark"),
           ("gloss", .40, r"china|vase|mug|enamel|lacquer|plastic|tile|glass|bottle|jar|lens|screen|pot\b|porcelain|bowl|paint|panel|vinyl|soda|shutter|leather|lamp|sink|helmet|violin|hurdle|saddle|plate|cup|cabinet|body|frame|glaze|ceramic|pottery|piano"))


def made_of(m):
    look, name = m.get("made") or m.get("look", "plain"), m.name.lower()
    for _, value, words_ in MADE_OF:
        if re.search(words_, name): return value
    if look == "plain" and re.search(r"cloth|fabric|linen|felt|wool|knit|cotton", name): look = "cloth"
    if look == "plain" and re.search(r"wood|oak|timber|bamboo|plank", name): look = "wood"
    return {"cloth": .70, "wood": .55}.get(look, 1.0)


def apart(obs):
    """Two parts whose faces lie in the same plane flicker into each other in the game. Lift the smaller part's face off the bigger one's."""
    planes = {}
    lift = min(.004, max((max(o.dimensions) for o in obs), default=1) * .004)
    for o in obs:
        if not len(o.data.polygons): continue
        turn = o.matrix_world.to_3x3()
        at = [o.matrix_world @ v.co for v in o.data.vertices]
        for p in o.data.polygons:
            n = (turn @ p.normal).normalized(); k = max(range(3), key=lambda i: abs(n[i]))
            if abs(n[k]) < .9995 or k == 2 and n[k] < 0: continue
            q = [at[i] for i in p.vertices]; u, w = [i for i in range(3) if i != k]
            r = (min(c[u] for c in q), min(c[w] for c in q), max(c[u] for c in q), max(c[w] for c in q))
            area = (r[2] - r[0]) * (r[3] - r[1])
            if area > lift * lift * 25: planes.setdefault((k, 1 if n[k] > 0 else -1), []).append((area, q[0][k], r, o, p.index))
    moves = {}
    for (k, side), faces in planes.items():
        faces.sort(key=lambda f: -f[0])
        placed = []  # (height towards the viewer, rectangle, part), the biggest first
        for area, d, r, o, face in faces:
            high = d * side
            for h, q, other in placed:
                if other is o or abs(h - high) > lift * .7: continue
                if min(r[2], q[2]) - max(r[0], q[0]) > lift and min(r[3], q[3]) - max(r[1], q[1]) > lift: high = h + lift
            placed.append((high, r, o))
            if high != d * side: moves.setdefault(o, {}).setdefault((k, round(d, 5)), high * side - d)
    for o, shifts in moves.items():
        back = o.matrix_world.inverted()
        for v in o.data.vertices:
            at = o.matrix_world @ v.co
            for (k, d), by in shifts.items():
                if abs(at[k] - d) < 2e-5: at[k] += by
            v.co = back @ at
        o.data.update()
    if moves: print('APART', len(moves), 'parts')


def export(name):
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=os.path.join(LIB, name + ".blend"))
    s = cycles(24)
    # Turn curves, text and modifiers into plain meshes. This happens in memory only; the .blend keeps them.
    deps = bpy.context.evaluated_depsgraph_get()
    flat = []
    for o in [o for o in s.objects if o.type in ('MESH', 'CURVE', 'FONT')]:
        d = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        d.use_auto_texspace = True; d.update()  # a curve keeps its own print space otherwise
        if o.matrix_world.determinant() < 0: d.flip_normals()
        n = bpy.data.objects.new(o.name, d); n.matrix_world = o.matrix_world.copy(); flat.append(n)
        n["look"] = "ink" if o.get("ink") else o.active_material["look"]; n["colour"] = o.active_material["colour"]
        o.hide_render = True
    for o in list(s.objects): bpy.data.objects.remove(o)
    for o in flat: s.collection.objects.link(o)

    def join(obs, label):
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1: bpy.ops.object.join()
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        obs[0].name = obs[0].data.name = label
        return obs[0]

    ink = [o for o in flat if o["look"] == "ink"]
    apart([o for o in flat if o["look"] != "ink"])
    if ink: settle(ink, [o for o in flat if o["look"] != "ink"])
    # Sorted before any joining, because joining deletes objects.
    group = {k: [o for o in flat if o["look"] == k] for k in ('glow', 'pane', 'ink', 'wood', 'print')}
    rest = [o for o in flat if o["look"] not in group]
    parts = []
    for look in ('glow', 'pane', 'ink'):
        obs = group[look]
        for o in obs:
            a = o.data.color_attributes.new("Col", 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set("color", np.tile(tone(rgb(o["colour"])), len(a.data)).astype(np.float32))
        if obs: parts.append(join(obs, look.capitalize()))
        if obs and look == 'ink': parts[-1].hide_render = True  # print casts no baked shade on its board
    # Planks keep their own grain by staying separate until the bake is done.
    body = group['wood'] + group['print'] + ([join(rest, "Rest")] if rest else [])
    img = bpy.data.images.new(name, SIZE.get(name, 1024), SIZE.get(name, 1024), alpha=True); img.generated_color = (.5, .45, .5, 1)
    for m in bpy.data.materials:
        if m.node_tree: n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = img; m.node_tree.nodes.active = n; n.select = True
    bpy.ops.object.select_all(action='DESELECT')
    for o in body:
        for l in [l.name for l in o.data.uv_layers if l.name != "Src"]: o.data.uv_layers.remove(o.data.uv_layers[l])  # "Src": a scanned piece still needs its own while baking (surfaces.py)
        o.data.uv_layers.active = o.data.uv_layers.new(name="UV"); o.data.uv_layers["UV"].active_render = True; o.select_set(True)
        if o.data.users > 1: o.data = o.data.copy()
    bpy.context.view_layer.objects.active = body[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0025)
    bpy.ops.object.mode_set(mode='OBJECT')
    s.render.bake.margin = 3; s.render.bake.use_clear = False
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=False, margin=3)
    mask = bpy.data.images.new("Made of", *img.size, alpha=False, is_data=True); mask.generated_color = (1, 1, 1, 1)
    for m in bpy.data.materials:
        if not m.node_tree: continue
        t = m.node_tree; t.nodes.active.image = mask; e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = [made_of(m)] * 3 + [1]
        for o in t.nodes:
            if o.type == 'OUTPUT_MATERIAL': t.links.new(e.outputs[0], o.inputs[0])
    s.cycles.samples = 1
    bpy.ops.object.bake(type='EMIT', use_clear=False, margin=3)
    a, b = np.empty(len(img.pixels), np.float32), np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(a); mask.pixels.foreach_get(b)
    a[3::4] = b[0::4]; img.alpha_mode = 'CHANNEL_PACKED'; img.pixels.foreach_set(a)
    img.filepath_raw = os.path.join(OUT, name + ".png"); img.file_format = 'PNG'; img.save()
    parts.append(join(body, "Body"))
    if "Src" in parts[-1].data.uv_layers: parts[-1].data.uv_layers.remove(parts[-1].data.uv_layers["Src"])
    bpy.ops.object.select_all(action='DESELECT')
    e = bpy.data.objects.new(name, None); s.collection.objects.link(e); e.select_set(True)
    for o in parts: o.parent = e; o.select_set(True); o.data.materials.clear()
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True, object_types={'EMPTY', 'MESH'}, axis_forward='-Z', axis_up='Y',
                             bake_space_transform=True, apply_scale_options='FBX_SCALE_ALL', colors_type='LINEAR', mesh_smooth_type='OFF', add_leaf_bones=False, bake_anim=False)
    print("EXPORTED", name, sum(len(p.vertices) - 2 for o in parts for p in o.data.polygons), "triangles, %.0f s" % (time.time() - t0))


