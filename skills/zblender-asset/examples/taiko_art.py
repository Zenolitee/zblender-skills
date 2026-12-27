import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fonts import ft
OUT = sys.argv[1]
rng = np.random.default_rng(3); random.seed(3)


def cloud(w, h, cx, cy):
    """Soft noise that joins up left to right."""
    a = rng.random((cy, cx)).astype("f"); a = np.hstack([a, a, a])
    im = Image.fromarray((a * 255).astype("uint8")).resize((w * 3, h), Image.BICUBIC)
    return np.asarray(im, "f")[:, w:2 * w] / 255


def lerp(a, b, t): return a + (np.array(b, "f") - a) * t[..., None]


# Keyaki under red-brown lacquer: across = round the drum, up = along it.
W, H = 2048, 768
u, v = np.meshgrid(np.linspace(0, 1, W, endpoint=False), np.linspace(0, 1, H))
warp = (cloud(W, H, 14, 3) - .5) * 3.2 + (cloud(W, H, 44, 9) - .5) * .8
arch = 2.6 * np.sin(u * math.tau * 3) ** 2 * np.sin(v * math.pi * 1.3 + u * math.tau * 2)     # the flame figure zelkova is known for
g = (u * 26 + warp + arch * .55) % 1
line = np.clip(1 - np.abs(g - .5) / .17, 0, 1) ** 1.4
im = np.zeros((H, W, 3), "f") + (146, 62, 34)
im = lerp(im, (176, 88, 42), np.clip((cloud(W, H, 18, 3) - .35) * 2, 0, 1))
im = lerp(im, (74, 27, 18), line * (.55 + .4 * cloud(W, H, 30, 5)))
im = lerp(im, (100, 40, 24), np.clip((cloud(W, H, 600, 40) - .55) * 3, 0, 1) * .5)         # pores
Image.fromarray(im.clip(0, 255).astype("uint8")).save(OUT + "/keyaki.png")

# Head: mitsudomoe on hide, greyed where the sticks land. Drawn large, shrunk.
S = 2048; C = S / 2; R = S * .34


def pt(r, a): return (C + r * R * math.cos(a), C - r * R * math.sin(a))


ink = Image.new("L", (S, S), 0); d = ImageDraw.Draw(ink)
for k in range(3):
    a0 = math.radians(90 + 120 * k); rc, h = .50, .37
    x, y = pt(rc, a0); d.ellipse((x - h * R, y - h * R, x + h * R, y + h * R), fill=255)
    span = math.radians(168); n = 80
    outer = [pt(rc + h + (.99 - rc - h) * min(1, i / n * 3), a0 + span * i / n) for i in range(n + 1)]
    inner = [pt(.99 - (.99 - rc + .06) * (1 - i / n) ** 1.9, a0 + span * i / n) for i in range(n, -1, -1)]
    d.polygon(outer + inner, fill=255)
ring = Image.new("L", (S, S), 0); d = ImageDraw.Draw(ring)
for r, wd in ((1.14, .055), (1.24, .022)):
    d.ellipse((C - r * R, C - r * R, C + r * R, C + r * R), outline=255, width=int(wd * R))


def paint(base, mask, colour, worn):
    a = np.asarray(mask, "f") / 255 * (1 - worn)
    return lerp(base, colour, a)


for name, col in (("head", (30, 26, 30)), ("headback", (34, 28, 28))):
    base = np.zeros((S, S, 3), "f") + (232, 214, 176)
    base = lerp(base, (214, 188, 142), np.clip((cloud(S, S, 7, 7) - .4) * 2, 0, 1))
    base = lerp(base, (240, 228, 198), np.clip((cloud(S, S, 24, 24) - .55) * 2.4, 0, 1))
    yy, xx = np.mgrid[0:S, 0:S].astype("f"); rr = np.hypot(xx - C, yy - C) / R
    base = lerp(base, (184, 150, 108), np.clip((rr - 1.05) / .45, 0, 1) * .75)                  # darker toward the stretched edge
    worn = np.clip(1 - rr / .7, 0, 1) * (.55 + .45 * cloud(S, S, 22, 22))
    base = lerp(base, (168, 140, 106), np.exp(-(rr / .3) ** 2) * .4)
    base = paint(base, ink, col, worn * .12 + np.clip(cloud(S, S, 260, 260) - .68, 0, 1) * np.clip(1.3 - rr, 0, 1))
    base = paint(base, ring, (158, 40, 34), np.clip(cloud(S, S, 90, 90) - .6, 0, 1))
    hit = Image.new("L", (S, S), 0); d = ImageDraw.Draw(hit)                                       # stick marks
    for i in range(110):
        x = C + random.gauss(0, .17) * R; y = C + random.gauss(0, .17) * R; a = random.uniform(-.5, .5) + .7; l = random.uniform(.012, .05) * R
        d.line((x - l * math.cos(a), y + l * math.sin(a), x + l * math.cos(a), y - l * math.sin(a)), fill=random.randint(50, 120), width=int(.019 * R))
    hit = hit.filter(ImageFilter.GaussianBlur(3))
    base = lerp(base, (122, 98, 74), np.asarray(hit, "f") / 255)
    out = Image.fromarray(base.clip(0, 255).astype("uint8")).convert("RGBA")
    out.resize((1024, 1024), Image.LANCZOS).save(OUT + f"/{name}.png")

# Name board
im = Image.new("RGB", (1024, 288), "#E9CF97"); d = ImageDraw.Draw(im)
for i in range(60):
    y = random.randint(0, 288); d.line((0, y, 1024, y + random.randint(-14, 14)), fill="#D9B97C", width=random.randint(1, 4))
d.rectangle((16, 16, 1008, 272), outline="#3A2416", width=14)
d.text((512, 146), "DRUM CLUB", "#1E1410", font=ft("arialbd.ttf", 124), anchor="mm")
d.rectangle((886, 190, 966, 256), fill="#B02A22"); d.text((926, 224), "DC", "#F8E8D0", font=ft("arialbd.ttf", 40), anchor="mm")
im.save(OUT + "/board.png")

# Tenugui: indigo, white waves, a white disc with the festival mark
W, H = 512, 1536
im = Image.new("RGB", (W, H), "#25427A"); d = ImageDraw.Draw(im)
def waves(top, bottom):
    s = 64
    for j, y in enumerate(range(top, bottom + 1, s // 2)):
        for x in range(-s * (j % 2) , W + s * 2, s * 2):
            for r, c in ((60, "#F2EEE2"), (46, "#25427A"), (32, "#F2EEE2"), (18, "#25427A")):
                d.pieslice((x - r, y - r, x + r, y + r), 180, 360, fill=c)
d.rectangle((0, 150, W, 184), fill="#F2EEE2")
d.ellipse((46, 800, 466, 1220), fill="#F2EEE2"); d.text((256, 1014), "FEST", "#B4302A", font=ft("arialbd.ttf", 150), anchor="mm")
d.rectangle((0, 1250, W, 1282), fill="#F2EEE2")
waves(1350, 1560)
im.save(OUT + "/towel.png")
