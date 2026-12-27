"""One command: draw the prints, build, bake, photograph, measure, compare.   python asset.py path/to/recipe.py [--install]
Writes .work/assets/<NAME>/ : sheet.jpg (look at this), out/<NAME>.fbx, _color.png, _metallic.png and _roughness.png, <NAME>.blend, after/*.png
The look comes from .work/style.json, {"preset": "toon", "wear": 0.5, "reference": ["Assets/crate.png"]}; STYLE = {...} in a recipe overrides it.
--install copies a passing model into the folder MODELS names in the recipe; the old one is kept in .work/assets/<NAME>/before."""
import ast, glob, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageOps
from fonts import ft
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.getcwd()  # run it from the project folder
# stylized is the plain default; every other preset lists only what it changes
DEFAULT = dict(wear=1, shade=1, shade_tint=None, floor=1, saturation=1, value=1, grain=1, bevel=1, detail=1, flat=False, texture=None, nearest=False, budget=1)
PRESETS = {
    "stylized": {},
    "realistic": dict(wear=.45, shade=1, shade_tint="#A8A29A", floor=1.1, saturation=.88, value=.9, grain=1.3, bevel=.5),
    "toon": dict(wear=1.7, shade=1, shade_tint="#B49CD8", floor=0, saturation=1.35, value=1.1, grain=0, bevel=1.9),
    "lowpoly": dict(wear=.4, shade=.7, floor=.6, saturation=1.1, grain=0, detail=.4, flat=True, texture=512, budget=.6),
    "grim": dict(wear=1.3, shade=1.2, shade_tint="#B0A488", floor=1.6, saturation=.4, value=.5, grain=1.8),
    "retro": dict(wear=.8, saturation=.9, grain=1.3, detail=.6, texture=256, nearest=True),
}
BLENDER = os.environ.get("BLENDER") or next((p for p in ["E:/Blender/blender.exe", shutil.which("blender") or "", *sorted(glob.glob("C:/Program Files/Blender Foundation/*/blender.exe"), reverse=True), "/Applications/Blender.app/Contents/MacOS/Blender"] if p and os.path.exists(p)), None) or sys.exit("Blender not found: set the BLENDER environment variable to its path"); recipe = os.path.abspath(sys.argv[1]); t0 = time.time(); spec = {}
for n in ast.parse(open(recipe, encoding="utf8").read()).body:
    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
        try: spec[n.targets[0].id] = ast.literal_eval(n.value)
        except ValueError: pass
OWN = os.path.join(ROOT, spec.get("MODELS", ""))  # where the old model is, and where --install puts the new one
style_file = os.path.join(ROOT, ".work", "style.json")
wishes = [json.load(open(style_file, encoding="utf-8-sig")) if os.path.exists(style_file) else {}, spec.get("STYLE", {})]
preset = wishes[1].get("preset") or wishes[0].get("preset", "stylized"); STYLE = dict(DEFAULT); refs = []
if preset not in PRESETS: sys.exit(f"Unknown style preset {preset!r}: choose from {', '.join(PRESETS)}")
STYLE.update(PRESETS[preset])
for w in wishes:
    unknown = set(w) - set(DEFAULT) - {"preset", "reference"}
    if unknown: sys.exit(f"Unknown style knob {', '.join(sorted(unknown))}: choose from {', '.join(DEFAULT)}")
    STYLE.update({k: v for k, v in w.items() if k in DEFAULT}); refs = w.get("reference", refs)
refs = [os.path.join(ROOT, p) for p in refs]
for p in refs:
    if not os.path.isfile(p): sys.exit(f"Style reference not found: {p}")
for k in ("NAME", "SIZE", "BUDGET"):
    if k not in spec: sys.exit(f"The recipe needs a plain {k} = ... at the top")
NAME = spec["NAME"]; WORK = os.path.join(ROOT, ".work", "assets", NAME); OUT, ART, BEFORE, AFTER = (os.path.join(WORK, d) for d in ("out", "art", "before", "after"))
first = not os.path.exists(WORK)
for d in (OUT, ART, BEFORE, AFTER): os.makedirs(d, exist_ok=True)
if first:  # the old model is kept once, before anything can overwrite it
    for e in (".fbx", ".png", "_color.png"):
        if os.path.exists(os.path.join(OWN, NAME + e)): shutil.copy(os.path.join(OWN, NAME + e), BEFORE)


def blender(*args):
    p = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(HERE, "inside.py"), "--", *args], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf8", errors="replace", timeout=280)
    if p.returncode: raise SystemExit("BLENDER FAILED\n" + "\n".join([l for l in (p.stdout + p.stderr).split("\n") if l.strip() and "HIPEW" not in l][-22:]))
    print("\n".join(l for l in p.stdout.split("\n") if l.startswith(("MADE", "EXPORTED", "APART", "NOTE"))))


art = recipe[:-3] + "_art.py"
if os.path.exists(art): subprocess.run([sys.executable, art, ART], check=True, stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONPATH=HERE))
old = os.path.join(BEFORE, NAME); has_old = os.path.exists(old + ".fbx"); old_png = next((old + e for e in ("_color.png", ".png") if os.path.exists(old + e)), "")  # a model may have no picture at all
with ThreadPoolExecutor(2) as pool:
    jobs = [pool.submit(blender, "build", recipe, WORK, json.dumps(STYLE))]
    if has_old and not os.path.exists(os.path.join(BEFORE, "measure.json")): jobs.append(pool.submit(blender, "photo", old + ".fbx", old_png, BEFORE, json.dumps({"only": ["quarter", "back", "front", "side"]})))
    for j in jobs: j.result()
with ThreadPoolExecutor(2) as pool:
    new = (os.path.join(OUT, NAME + ".fbx"), os.path.join(OUT, NAME + ".png"), AFTER)
    for j in [pool.submit(blender, "photo", *new, json.dumps({"close": spec.get("CLOSE"), "render": 1, "nearest": STYLE["nearest"]})), pool.submit(blender, "photo", *new, json.dumps({"measure": 1}))]: j.result()

m = json.load(open(os.path.join(AFTER, "measure.json"))); want = spec["SIZE"]; bad = []
def check(ok, text): print(("ok    " if ok else "FIX   ") + text); ok or bad.append(text)
if has_old: b = json.load(open(os.path.join(BEFORE, "measure.json"))); print(f"The old model: {b['triangles']} triangles, size {b['size']} m, lowest point {b['floor']}")
# the baked picture keeps the substance in its alpha; games get ordinary pictures split out of it
im = Image.open(os.path.join(OUT, NAME + ".png")).convert("RGBA"); al = im.getchannel("A"); im.convert("RGB").save(os.path.join(OUT, NAME + "_color.png"))
al.point([255 if .775 * 255 < v < .93 * 255 else 0 for v in range(256)]).save(os.path.join(OUT, NAME + "_metallic.png"))
al.point([90 if .775 * 255 < v < .93 * 255 else 62 if .325 * 255 < v < .475 * 255 else 209 for v in range(256)]).save(os.path.join(OUT, NAME + "_roughness.png"))
files = [NAME + e for e in (".fbx", "_color.png", "_metallic.png", "_roughness.png")]
budget = round(spec["BUDGET"] * STYLE["budget"])
check(m["triangles"] <= budget, f"{m['triangles']} triangles, budget {budget}")
check(all(abs(a - b) <= max(.12 * b, .004) for a, b in zip(m["size"], want)), f"size {m['size']} m, wanted {list(want)}")
check(spec.get("HANGS") or abs(m["floor"]) < max(.002, .01 * max(want)) or has_old and abs(m["floor"] - b["floor"]) < .004, f"lowest point at z = {m['floor']} (0 stands on the floor; HANGS = True for wall and ceiling things)")
check(STYLE["grain"] < .5 or m["flat share"] < .30, f"{m['flat share']:.0%} of the surface is flat, empty cloth, wood, stone or paper (under 30 %; smooth plastic and metal are not counted{'; not held against a style without grain' if STYLE['grain'] < .5 else ''})")
check(m["made of"].get("unnamed", 0) < .15, f"made of {m['made of']}; 'unnamed' = the material's name does not say what it is (under 15 %)")
check(m["picture used"] > .42, f"{m['picture used']:.1%} of the texture is used (over 42 %)")
check(m["inside-out share"] < .012, f"{m['inside-out share']:.1%} of what you see is the back of a face {m['inside-out at'] or ''}")
check(m["black share"] < .12, f"{m['black share']:.0%} baked black (under 12 %)")
check(not m["floating"], f"pieces touching nothing: {m['floating'] or 'none'}")

F = ft("arialbd.ttf", 22); S = 480; cells = []
def cell(path, label):
    if os.path.exists(path): cells.append((Image.open(path).convert("RGB"), label))
if has_old: cell(os.path.join(BEFORE, "quarter.png"), "BEFORE")
for k, l in (("quarter", "AFTER"), ("back", "back"), ("front", "front"), ("side", "side"), ("top", "top"), ("close0", "close 1"), ("close1", "close 2")): cell(os.path.join(AFTER, k + ".png"), l)
far = Image.open(os.path.join(AFTER, "far.png")).convert("RGB"); field = Image.new("RGB", (S, S), far.getpixel((2, 2))); field.paste(far, ((S - 110) // 2, (S - 110) // 2)); cells.append((field, "small, as seen from afar"))
cells.append((Image.open(os.path.join(OUT, NAME + "_color.png")).resize((S, S), Image.NEAREST if STYLE["nearest"] else Image.LANCZOS), "texture"))
for p in refs: cells.append((ImageOps.pad(Image.open(p).convert("RGB"), (S, S), color="#ddd"), "YOURS: " + os.path.basename(p)))
cols = 5 if len(cells) > 8 else 4; sh = Image.new("RGB", (cols * S, -(-len(cells) // cols) * S), "white"); d = ImageDraw.Draw(sh)
for i, (im, l) in enumerate(cells):
    x, y = i % cols * S, i // cols * S; sh.paste(im.resize((S, S), Image.LANCZOS), (x, y)); d.rectangle((x, y, x + 14 + d.textlength(l, F), y + 32), fill="#222"); d.text((x + 7, y + 4), l, fill="white", font=F)
n = 1
while os.path.exists(os.path.join(WORK, f"sheet{n}.jpg")): n += 1
sh.save(os.path.join(WORK, f"sheet{n}.jpg"), quality=90); shutil.copy(os.path.join(WORK, f"sheet{n}.jpg"), os.path.join(WORK, "sheet.jpg"))
print(f"\nPass {n}, style {preset}, {time.time() - t0:.0f} s. {'NUMBERS OK' if not bad else str(len(bad)) + ' TO FIX'}. Now open {WORK}/sheet.jpg and judge it with your own eyes.".replace("\\", "/"))
if "--install" in sys.argv:
    if bad: sys.exit("Not installed: fix the points above first")
    if not spec.get("MODELS"): sys.exit('Not installed: name the folder in the recipe, MODELS = "Assets/Models"')
    os.makedirs(OWN, exist_ok=True)
    for f in files: shutil.copy(os.path.join(OUT, f), OWN)
    print("INSTALLED in", OWN)
