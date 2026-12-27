"""Blender side of asset.py: build and bake a recipe, or photograph and measure an exported model."""
import os, sys, math, json, importlib.util
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import kit
from kit import L, T
what, *a = sys.argv[sys.argv.index("--") + 1:]


def build(recipe, work, style):
    T.ART = os.path.join(work, "art"); L.LIB = work; L.OUT = os.path.join(work, "out"); L.STYLE.update(json.loads(style))
    s = importlib.util.spec_from_file_location("recipe", recipe); r = importlib.util.module_from_spec(s); s.loader.exec_module(r)
    L.SIZE = {r.NAME: L.STYLE.get("texture") or getattr(r, "TEXTURE", 1024)}; L.HAND = max(r.SIZE) < .4 or getattr(r, "HANGS", False)  # small things get fine wear and no floor shade
    c = L.fresh(r.NAME); r.build(); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(work, r.NAME + ".blend")); print("MADE", r.NAME, len(c.objects), "pieces")
    deps = bpy.context.evaluated_depsgraph_get(); heavy = {}
    for o in c.objects:
        if o.type not in ('MESH', 'CURVE', 'FONT'): continue
        e = o.evaluated_get(deps); d = e.to_mesh(); k = o.name.split(".")[0]; heavy[k] = heavy.get(k, 0) + sum(len(p.vertices) - 2 for p in d.polygons); e.to_mesh_clear()
    print("NOTE  most triangles:", ", ".join(f"{k} {v}" for k, v in sorted(heavy.items(), key=lambda a: -a[1])[:7]))
    L.export(r.NAME)


def photograph(fbx, png, out, info):
    info = json.loads(info); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=fbx)
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']; body = [o for o in obs if o.name.startswith("Body")] or obs
    m = bpy.data.materials.new("baked"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; join = t.links.new
    im = t.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(png) if png else bpy.data.images.new("none", 8, 8, alpha=True); im.image.alpha_mode = 'CHANNEL_PACKED'; im.interpolation = 'Closest' if info.get("nearest") else 'Linear'; join(im.outputs[0], b.inputs["Base Color"])
    def band(lo, hi): return kit._math(t, 'MULTIPLY', kit._math(t, 'GREATER_THAN', im.outputs[1], lo), kit._math(t, 'LESS_THAN', im.outputs[1], hi))
    join(band(.775, .93), b.inputs["Metallic"]); shiny = kit._math(t, 'ADD', band(.775, .93), band(.325, .475)); join(kit._math(t, 'SUBTRACT', .82, kit._math(t, 'MULTIPLY', shiny, .58)), b.inputs["Roughness"])
    # a little relief out of light and dark in the picture, so surfaces read as a lit game material
    bump = t.nodes.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = .0018; bump.inputs["Strength"].default_value = .8
    bw = t.nodes.new("ShaderNodeRGBToBW"); join(im.outputs[0], bw.inputs[0]); join(bw.outputs[0], bump.inputs["Height"]); join(bump.outputs[0], b.inputs["Normal"])
    tinted = bpy.data.materials.new("vertex"); tinted.use_nodes = True; q = tinted.node_tree; v = q.nodes.new("ShaderNodeVertexColor"); q.links.new(v.outputs[0], q.nodes["Principled BSDF"].inputs["Base Color"])
    clear = bpy.data.materials.new("clear"); clear.use_nodes = True; q = clear.node_tree.nodes["Principled BSDF"].inputs; q["Alpha"].default_value, q["Roughness"].default_value = .18, .05
    for o in obs:
        use = m if o in body and png else clear if o.name.startswith("Pane") else tinted
        if use is tinted and not o.data.color_attributes and o.data.materials: continue  # someone else's model: keep its own materials
        o.data.materials.clear(); o.data.materials.append(use)
    P = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]; lo, hi = (Vector([f(p[k] for p in P) for k in range(3)]) for f in (min, max)); mid, size = (lo + hi) / 2, (hi - lo).length
    s = L.cycles(40); s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new("Sky"); s.world = w; w.use_nodes = True; g = w.node_tree.nodes["Background"].inputs; g[0].default_value, g[1].default_value = (.75, .82, 1, 1), .75
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sun.data.energy, sun.data.angle, sun.data.color = 3, .05, (1, .93, .82); sun.rotation_euler = (math.radians(48), 0, math.radians(-38)); s.collection.objects.link(sun)
    f = bpy.data.meshes.new("Floor"); f.from_pydata([(-40, -40, lo.z), (40, -40, lo.z), (40, 40, lo.z), (-40, 40, lo.z)], [], [(0, 1, 2, 3)])
    fm = bpy.data.materials.new("Floor"); fm.use_nodes = True; fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = L.rgb("E4DCE0"); f.materials.append(fm); s.collection.objects.link(bpy.data.objects.new("Floor", f))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60; cam.data.clip_start = .001
    def shot(name, away, look=mid, frame=size, px=640):
        d = Vector(away).normalized(); cam.location = Vector(look) + d * frame * 1.75; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        s.render.resolution_x = s.render.resolution_y = px; s.render.filepath = os.path.join(out, name + ".png"); bpy.ops.render.render(write_still=True)
    only = [] if info.get("measure") else info.get("only"); views = {"quarter": (-.62, -1, .52), "back": (.62, 1, .55), "front": (0, -1, .12), "side": (-1, -.12, .15), "top": (-.1, -.55, 1)}
    for k, d in views.items():
        sun.rotation_euler.z = math.radians(142 if k == "back" else -38)  # the back is lit too, or its faults hide in shade
        if only is None or k in only: shot(k, d)
    sun.rotation_euler.z = math.radians(-38)
    if only is None:
        cx = (lo.x + hi.x) / 2
        for i, p in enumerate((info.get("close") or [(cx, lo.y, lo.z + (hi.z - lo.z) * .72), (cx, lo.y, lo.z + (hi.z - lo.z) * .28)])[:2]): shot(f"close{i}", (-.35, -1, .35), p, size * .42)
        shot("far", views["quarter"], px=110)

    if info.get("render"): return

    # ---- Measuring ----
    r = {"triangles": sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons), "size": [round(x, 4) for x in hi - lo], "floor": round(lo.z, 4)}
    W, H = im.image.size; px = np.empty(W * H * 4, 'f'); im.image.pixels.foreach_get(px); px = px.reshape(H, W, 4); used = np.zeros((H, W), bool)
    for o in body:
        if not o.data.uv_layers: continue
        uv = o.data.uv_layers[0].data; o.data.calc_loop_triangles()
        for tri in o.data.loop_triangles:
            q = np.array([uv[i].uv[:] for i in tri.loops]) * (W, H); x0, y0 = np.floor(q.min(0)).astype(int).clip(0); x1, y1 = np.ceil(q.max(0)).astype(int); x1, y1 = min(x1, W), min(y1, H)
            if x1 <= x0 or y1 <= y0: continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            e = [(q[(k + 1) % 3][0] - q[k][0]) * (gy - q[k][1]) - (q[(k + 1) % 3][1] - q[k][1]) * (gx - q[k][0]) for k in range(3)]
            used[y0:y1, x0:x1] |= ((e[0] >= 0) & (e[1] >= 0) & (e[2] >= 0)) | ((e[0] <= 0) & (e[1] <= 0) & (e[2] <= 0))
    r["picture used"] = round(float(used.mean()), 3); grey = px[..., :3].mean(-1); n = 12; h, w_ = H // n * n, W // n * n
    cells = lambda A: A[:h, :w_].reshape(h // n, n, w_ // n, n).swapaxes(1, 2).reshape(-1, n * n)
    full = (cells(used) & ((cells(px[..., 3]) < .325) | ((cells(px[..., 3]) > .475) & (cells(px[..., 3]) < .775)) | (cells(px[..., 3]) > .93))).all(1); sd = cells(grey)[full].std(1) if full.any() else np.zeros(1)
    r["flat share"] = round(float((sd < .009).sum() * full.any() / max(1, cells(used).all(1).sum())), 3); r["black share"] = round(float((grey[used] < .02).mean()), 3) if used.any() else 1
    al = px[..., 3][used]; bands = (("metal", .775, .93), ("cloth", .625, .775), ("wood", .475, .625), ("gloss", .325, .475), ("rough", 0, .325), ("unnamed", .93, 2))
    r["made of"] = {k: round(float(((al >= p) & (al < q)).mean()), 3) for k, p, q in bands if ((al >= p) & (al < q)).mean() > .001}
    V, F = [], []
    for o in obs:
        k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[k + i for i in p.vertices] for p in o.data.polygons]
    tree = BVHTree.FromPolygons(V, F); seen = wrong = 0; spots = {}
    for name, d in views.items():
        d = Vector(d).normalized(); x = d.cross(Vector((0, 0, 1))).normalized(); y = x.cross(d)
        for i in range(70):
            for j in range(70):
                hit, nn = tree.ray_cast(mid + d * size + x * ((i / 69 - .5) * size) + y * ((j / 69 - .5) * size), -d)[:2]
                if hit is None: continue
                seen += 1
                if nn.dot(d) < -.02: wrong += 1; spots[name] = tuple(round(c, 3) for c in hit)
    r["inside-out share"] = round(wrong / max(1, seen), 3); r["inside-out at"] = spots if wrong else {}
    # Pieces that touch nothing
    ids = {}; key = [ids.setdefault(tuple(round(c, 5) for c in p), len(ids)) for p in V]; dad = list(range(len(ids)))
    def find(i):
        while dad[i] != i: dad[i] = dad[dad[i]]; i = dad[i]
        return i
    for face in F:
        for i in face[1:]: dad[find(key[i])] = find(key[face[0]])
    piece = {}
    for fi, face in enumerate(F): piece.setdefault(find(key[face[0]]), []).append(fi)
    B = []
    for fs in piece.values(): q = np.array([V[i] for k in fs for i in F[k]]); B.append((q.min(0) - .0006, q.max(0) + .0006))
    lows, highs = np.array([b[0] for b in B]), np.array([b[1] for b in B])
    alone = [i for i, (p, q) in enumerate(B) if p[2] > lo.z + .003 and ((lows <= q).all(1) & (highs >= p).all(1)).sum() < 2]
    r["pieces"], r["floating"] = len(B), [tuple(round(float(c), 3) for c in (B[i][0] + B[i][1]) / 2) for i in alone[:8]]
    json.dump(r, open(os.path.join(out, "measure.json"), "w")); print("MEASURED", out)


build(*a) if what == "build" else photograph(*a)
