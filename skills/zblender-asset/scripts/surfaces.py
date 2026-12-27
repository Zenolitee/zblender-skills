"""Materials from photographs and prints, scanned pieces, soft blobs and small plants. Photos are CC0 from polyhaven.com (see CREDITS.md)."""
import bpy, math, os
from mathutils import Vector, Matrix
from library import mat, spin, pipe, sheet, put, mesh, mix, finish, rgb, fewer, STYLE, HERE
R = math.radians
PH = os.path.join(HERE, "..", "photos")
ART = ""  # set by inside.py


# ---- Materials from photographs and prints ----
def image(path):
    i = bpy.data.images.load(path, check_existing=True)
    if not i.packed_file: i.pack()
    return i


def surf(name, tex, tint=None, size=1.0, look='plain', much=1.0, wear=.3, turn=(0, 0, 0)):
    """A photographed surface, size metres across, wrapped on from three sides. tint: keep the pattern, change the colour."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; m["look"], m["colour"] = look, tint or "B0A898"; m.diffuse_color = rgb(m["colour"])
    t = m.node_tree; out = t.nodes["Principled BSDF"]
    co, mv, im = (t.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexImage"))
    im.image, im.projection, im.projection_blend = image(os.path.join(PH, "surfaces", tex + "_d.jpg")), 'BOX', .2
    mv.inputs["Scale"].default_value = [1 / size] * 3; mv.inputs["Rotation"].default_value = turn
    t.links.new(co.outputs["Object"], mv.inputs[0]); t.links.new(mv.outputs[0], im.inputs[0]); c = im.outputs[0]
    if tint:
        px = image_mean(im.image); bw = t.nodes.new("ShaderNodeRGBToBW"); t.links.new(c, bw.inputs[0])
        k = t.nodes.new("ShaderNodeMath"); k.operation = 'POWER'; q = t.nodes.new("ShaderNodeMath"); q.operation = 'DIVIDE'; t.links.new(bw.outputs[0], q.inputs[0]); q.inputs[1].default_value = px
        t.links.new(q.outputs[0], k.inputs[0]); k.inputs[1].default_value = much
        v = t.nodes.new("ShaderNodeVectorMath"); v.operation = 'SCALE'; v.inputs[0].default_value = rgb(tint)[:3]; t.links.new(k.outputs[0], v.inputs["Scale"]); c = v.outputs[0]
    if STYLE["grain"] != 1:  # fade the photo towards its average colour, or push it further
        c = mix(t, 'MIX', STYLE["grain"], rgb(tint) if tint else image_mean(im.image, True), c); c.node.clamp_factor = False
    f = t.nodes.new("ShaderNodeGroup"); f.node_tree = finish(); f.inputs[1].default_value = wear
    t.links.new(c, f.inputs[0]); t.links.new(f.outputs[0], out.inputs["Base Color"])
    return m


def image_mean(i, colour=False):
    import numpy as np
    a = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(a); a = a.reshape(-1, 4)[::97, :3]
    a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    if colour: return [*map(float, a.mean(0)), 1]
    return float((a @ np.array([.2126, .7152, .0722])).mean())


def pic(file, across="XZ", flip=False):
    """A print that covers the whole shape. across: which way it lies; ROUND wraps it about the middle."""
    name = "Print paper " + file + across + str(flip); m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; m["look"], m["colour"] = 'print', "FFFFFF"
    t = m.node_tree; co, sep, com, im = (t.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeCombineXYZ", "ShaderNodeTexImage"))
    im.image = image(os.path.join(ART, file + ".png")); im.extension = 'EXTEND'; t.links.new(co.outputs["Generated"], sep.inputs[0])
    u, v = (0, 2) if across in ("XZ", "ROUND") else (0, 1) if across == "XY" else (1, 2)
    U = sep.outputs[u]
    def do(op, a, b):
        n = t.nodes.new("ShaderNodeMath"); n.operation = op
        for k, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: t.links.new(x, n.inputs[k])
        return n.outputs[0]
    if across == "ROUND": U = do('FRACT', do('ADD', do('DIVIDE', do('ARCTAN2', do('SUBTRACT', sep.outputs[0], .5), do('SUBTRACT', .5, sep.outputs[1])), math.tau), .5), 0)
    if flip: U = do('SUBTRACT', 1, U)
    t.links.new(U, com.inputs[0]); t.links.new(sep.outputs[v], com.inputs[1]); t.links.new(com.outputs[0], im.inputs[0])
    f = t.nodes.new("ShaderNodeGroup"); f.node_tree = finish(); f.inputs[1].default_value = 0
    t.links.new(im.outputs[0], f.inputs[0]); t.links.new(f.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def scan(src, part=None, at=(0, 0, 0), rot=(0, 0, 0), scale=1, tris=None, tint=None, kind="", gain=1.0):
    """A scanned CC0 piece with its own texture, thinned to tris. Its origin moves to the middle of its underside. kind: word for made_of()."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(PH, src, src + ".gltf"))
    got = [o for o in bpy.data.objects if o not in before]; home = bpy.context.scene.collection.children[0]; out = None
    for o in got:
        if o.type != 'MESH' or part and not o.name.startswith(part): continue
        w = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); o.data.transform(w)
        if out is None: out = o
        else:
            with bpy.context.temp_override(active_object=out, object=out, selected_editable_objects=[out, o], selected_objects=[out, o]): bpy.ops.object.join()
    for o in got:
        try:
            if o != out: bpy.data.objects.remove(o)
        except ReferenceError: pass
    d = out.data; lo, hi = (Vector([f(v.co[k] for v in d.vertices) for k in range(3)]) for f in (min, max))
    d.transform(Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    d.uv_layers[0].name = "Src"
    for l in [l.name for l in d.color_attributes]: d.color_attributes.remove(d.color_attributes[l]) # a scan's own colours would black out the rest
    for l in [l.name for l in d.uv_layers if l.name != "Src"]: d.uv_layers.remove(d.uv_layers[l])
    d.calc_loop_triangles(); n = len(d.loop_triangles)
    tris = tris and tris * STYLE["detail"]
    if tris and n > tris: k = out.modifiers.new("Thinner", 'DECIMATE'); k.ratio = tris / n
    for m in d.materials:
        m["look"], m["colour"] = 'plain', tint or "FFFFFF"; m.name = f"Scan {kind} {src} {tint or ''}"
        t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED')
        for s in ("Metallic", "Alpha", "Normal", "Roughness"):
            for l in list(b.inputs[s].links): t.links.remove(l)
        b.inputs["Metallic"].default_value, b.inputs["Alpha"].default_value = 0, 1
        c = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
        for q in t.nodes:
            if q.type == 'TEX_IMAGE' and not q.inputs[0].links: u = t.nodes.new("ShaderNodeUVMap"); u.uv_map = "Src"; t.links.new(u.outputs[0], q.inputs[0])
            if q.type == 'TEX_IMAGE' and q.image and not q.image.packed_file: q.image.pack()
        if c and (tint or gain != 1): c = mix(t, 'MULTIPLY', 1, c, [x * gain for x in rgb(tint or "FFFFFF")[:3]] + [1])
        f = t.nodes.new("ShaderNodeGroup"); f.node_tree = finish(); f.inputs[1].default_value = 0
        if c: t.links.new(c, f.inputs[0]); t.links.new(f.outputs[0], b.inputs["Base Color"])
    if out.name not in home.objects: home.objects.link(out)
    for c in list(out.users_collection):
        if c != home: c.objects.unlink(out)
    out.location, out.rotation_mode, out.rotation_euler, out.scale = at, 'XYZ', rot, [scale] * 3 if isinstance(scale, (int, float)) else scale
    return out


def blob(name, balls, material, voxel, smooth=6, thin=None, at=(0, 0, 0)):
    """Clay: balls (centre, size, turn) melted into one skin."""
    import bmesh
    bm = bmesh.new()
    for c, s, *t in balls:
        w = Matrix.Translation(c) @ (Matrix.Rotation(t[0][0], 4, 'X') @ Matrix.Rotation(t[0][1], 4, 'Y') @ Matrix.Rotation(t[0][2], 4, 'Z') if t else Matrix()) @ Matrix.Diagonal((*s, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1, matrix=w)
    o = put(name, mesh(name, bm), material, at)
    for k in list(o.modifiers): o.modifiers.remove(k)
    v = o.modifiers.new("One skin", 'REMESH'); v.mode, v.voxel_size, v.use_smooth_shade = 'VOXEL', voxel, True
    s = o.modifiers.new("Soft", 'SMOOTH'); s.factor, s.iterations = .5, smooth
    if STYLE["detail"] < 1: thin = (thin or 1) * STYLE["detail"] ** 2
    if thin: d = o.modifiers.new("Thinner", 'DECIMATE'); d.ratio = thin
    if STYLE["flat"]: v.use_smooth_shade = False
    return o


wood = lambda c="A9744A", d="7E5232", ax='X': mat(f"Wood {c} {ax}", c, d, 'wood', ax)
cedar = lambda c="9A7452", s=.8: surf("Old boards " + c, "japanese_cedar_planks", c, s, wear=.35)
steel = lambda c="9EA4AC": mat("Steel " + c, c, wear=.5)
paint = lambda c, d=None: surf("Painted enamel " + c, "green_metal_rust", c, 1.3, much=.35, wear=.45)
stone = lambda c="A9A59C", s=.7: surf("Stone " + c, "brushed_concrete", c, s * .6, much=1.5, wear=.5)
concrete = lambda c="B4B0A6": surf("Concrete " + c, "brushed_concrete", c, .9, wear=.4)
cloth = lambda c, s=.12: surf("Cloth " + c, "hessian_230", c, s, 'cloth', .6, 0)
wool = lambda c, s=.12: surf("Wool " + c, "knitted_fleece", c, s, 'cloth', .9, 0)
flat = lambda c, d=None, n="Paint": mat(f"{n} {c}", c, d, wear=.3)


def bloom(x, y, z, r, c, eye="F5C542", tilt=(0, 0, 0)):
    """Five cupped petals round an eye."""
    m = flat(c, n="Petal"); b = Matrix.Translation((x, y, z)) @ (Matrix.Rotation(tilt[2], 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'X'))
    for i in range(5):
        a = i / 5 * math.tau; d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-math.sin(a), math.cos(a), 0))
        def fn(u, v): w = math.sin(math.pi * min(1, v * .85 + .12)) * .62; return b @ (d * r * v + s * r * w * (u - .5) * 1.5 + Vector((0, 0, r * (.45 * v * v + .25 * (u - .5) ** 2))))
        sheet("Petal", fn, 2, 3, 0, m, subdiv=0)
    o = spin("Eye", [(r * .24, 0), (r * .2, r * .16), (0, r * .22)], flat(eye, n="Pollen"), steps=7); o.matrix_world = b
def leaf(a, d, length, wide, m, droop=.5):
    d = Vector(d).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); a = Vector(a)
    def fn(u, v): return a + d * length * v + Vector((0, 0, -droop * length * v * v)) + s * wide * (u - .5) * 2 * math.sin(math.pi * (.06 + .9 * v)) + Vector((0, 0, abs(u - .5) * wide * .7))
    return sheet("Leaf", fn, 2, 4, 0, m, subdiv=0)
def bunch(x, y, z, r, colours, n, rng, high=.18):
    """A cluster of flowers over leaves."""
    g = [flat("6FA05A", "3F7345", "Leaf"), flat("5C9464", "376B47", "Leaf")]
    for i in range(int(n * 2.2)):
        a = i * 2.4; q = rng.uniform(.2, .9); leaf((x + math.cos(a) * r * q * .6, y + math.sin(a) * r * q * .6, z), (math.cos(a), math.sin(a), rng.uniform(.5, 1.5)), rng.uniform(.6, 1) * high, high * .16, g[i % 2], .35)
    for i in range(n):
        a = i * 2.4; q = math.sqrt((i + .5) / n); px, py, pz = x + math.cos(a) * r * q, y + math.sin(a) * r * q, z + high * rng.uniform(.75, 1.1) * (1.1 - .35 * q)
        pipe("Stem", [(x + math.cos(a) * r * q * .5, y + math.sin(a) * r * q * .5, z), (px, py, pz)], .0035, g[0], sides=4)
        bloom(px, py, pz, high * rng.uniform(.17, .23), colours[i % len(colours)], tilt=(R(rng.uniform(8, 40)) * q, 0, a + R(90)))


