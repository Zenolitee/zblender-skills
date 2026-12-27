import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fonts import ft as font
OUT = sys.argv[1]
def ft(size): return font("arialbd.ttf", size)
rng = random.Random(4)

# Leaves: the same outline coordinates as the recipe: x -.55...55 across, y 0..1.05 base to tip.
S = 512
def P(x, y): return ((x + .55) / 1.1 * S, (1 - y / 1.05) * S)
OUTLINE = [(0, .17), (.14, .01), (.34, .03), (.5, .24), (.53, .41), (.32, .47), (.2, .56), (.21, .72), (.11, .9), (0, 1.04)]
OUTLINE += [(-x, y) for x, y in OUTLINE[-2:0:-1]]
for name, deep, light, vein in (("leaf_a", (52, 112, 52), (96, 158, 66), (168, 204, 122)), ("leaf_b", (84, 146, 60), (142, 188, 78), (196, 222, 140)), ("leaf_y", (176, 160, 52), (222, 196, 74), (240, 222, 140))):
    a = np.linspace(1, 0, S)[:, None, None]  # light towards the tip
    base = np.array(deep) * (1 - a * .15) + np.array(light) * a * .15
    im = Image.fromarray(np.broadcast_to(base, (S, S, 3)).astype(np.uint8).copy())
    m = Image.new("L", (S // 16, S // 16)); m.putdata([rng.randint(0, 110) for _ in range(m.width * m.height)])
    im.paste(Image.new("RGB", (S, S), light), (0, 0), m.resize((S, S), Image.BICUBIC))
    d = ImageDraw.Draw(im)
    d.line([P(*p) for p in OUTLINE + OUTLINE[:1]], light, 16, "curve")
    o = (0, .2)
    def v(pts, w):
        d.line([P(*p) for p in pts], vein, w, "curve")
    v([o, (0, .55), (0, .98)], 10)
    for s in (-1, 1):
        v([o, (s * .22, .27), (s * .48, .38)], 8); v([o, (s * .2, .12), (s * .34, .08)], 5)
        for y in (.42, .6, .75):
            v([(0, y), (s * .08, y + .08), (s * .16, y + .13)], 4)
        v([(s * .24, .29), (s * .36, .22), (s * .46, .2)], 4)
    if name == "leaf_y":
        for _ in range(7):
            x, y = P(rng.uniform(-.35, .35), rng.uniform(.15, .7)); r = rng.uniform(6, 20); d.ellipse((x - r, y - r, x + r, y + r), (146, 104, 44))
    im.save(f"{OUT}/{name}.png")

# Flowers, seen straight into the trumpet: white throat, five rays, some with a white rim.
N = 512
yy, xx = np.mgrid[0:N, 0:N]; x = (xx - N / 2) / (N / 2); y = (N / 2 - yy) / (N / 2); r = np.hypot(x, y); th = np.arctan2(y, x)
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def blend(base, colour, f): return base + (np.array(colour, float) - base) * f[..., None]
for name, col, edge, ray, rim in (("fl_blue", (48, 98, 214), (86, 150, 236), (130, 70, 190), 0), ("fl_purple", (112, 46, 158), (150, 82, 194), (196, 72, 158), 1), ("fl_pink", (220, 52, 108), (240, 112, 150), (250, 170, 196), 1)):
    im = np.zeros((N, N, 3)) + col
    im = blend(im, edge, ss(.55, .95, r))
    rays = np.maximum(0, np.cos(5 * th - math.pi / 2)) ** 10
    im = blend(im, ray, rays * ss(.2, .4, r) * .6)
    im = blend(im, ray, (1 - ss(.3, .62, r)) * .35)
    im = blend(im, (255, 255, 255), rays ** 6 * ss(.15, .3, r) * (1 - ss(.45, .85, r)) * .4)
    fine = np.maximum(0, np.cos(35 * th)) ** 6
    im = blend(im, edge, fine * ss(.4, .7, r) * .35)
    im = blend(im, (253, 250, 244), 1 - ss(.22, .42, r + .05 * rays))
    im = blend(im, (246, 232, 170), 1 - ss(.08, .17, r))
    if rim: im = blend(im, (255, 248, 250), ss(.88, .95, r - .03 * rays))
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(f"{OUT}/{name}.png")

# The tag tied to the ring: 1 : 2
W, H = 512, 1024
im = Image.new("RGB", (W, H), (250, 244, 228)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, W, 190), fill=(36, 70, 140))
d.text((W / 2, 126), "FLOWER FAIR", (250, 244, 228), ft(62), anchor="mm")
d.ellipse((W / 2 - 16, 14, W / 2 + 16, 46), fill=(250, 244, 228))
d.text((W / 2, 410), "MORNING", (30, 30, 40), ft(88), anchor="mm")
d.text((W / 2, 590), "GLORY", (30, 30, 40), ft(132), anchor="mm")
cx, cy = W / 2, 890
d.ellipse((cx - 90, cy - 90, cx + 90, cy + 90), fill=(62, 100, 200))
for k in range(5):
    a = k * math.tau / 5 - math.pi / 2; d.line((cx, cy, cx + 82 * math.cos(a), cy + 82 * math.sin(a)), (170, 140, 225), 14)
d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=(253, 250, 244)); d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(240, 210, 90))
d.rectangle((14, 204, W - 14, H - 14), outline=(36, 70, 140), width=10)
im.save(OUT + "/tag.png")

# Stamp and water marks on the pot (transparent)
S = 512
im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
ink = (244, 232, 214, 235)
d.ellipse((30, 30, S - 30, S - 30), outline=ink, width=22)
d.text((S / 2, 180), "BLOOM", ink, ft(84), anchor="mm")
d.text((S / 2, 355), "POTTERY", ink, ft(62), anchor="mm")
im.save(OUT + "/seal.png")
W, H = 1024, 256
m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
for _ in range(90):
    cx = rng.uniform(0, W); cy = H - abs(rng.gauss(0, 60)); rx = rng.uniform(15, 60); d.ellipse((cx - rx, cy - rx * .5, cx + rx, cy + rx * .9), fill=rng.randint(20, 60))
m = m.filter(ImageFilter.GaussianBlur(9))
im = Image.new("RGBA", (W, H), (238, 214, 192, 0)); im.putalpha(m); im.save(OUT + "/salt.png")
