import sys, math, random
from PIL import Image, ImageDraw, ImageFilter
from fonts import ft
OUT = sys.argv[1]
r = random.Random(4)

def grain(im, amount, cell):
    w, h = im.size
    n = Image.effect_noise((w // cell, h // cell), 60).resize((w, h), Image.BICUBIC).convert("RGB")
    return Image.blend(im, Image.composite(im, n, Image.new("L", (w, h), 255 - 0)), 0) if not amount else Image.blend(im, Image.blend(im, n, .5), amount)

# ---- patchwork quilt: 28 squares round, 4 down. Same grid as the puffs in the recipe.
NC, NR, S = 28, 4, 144
RED, PINK, CREAM, ROSE, TEAL, GOLD = "#C8453F", "#EC9AA2", "#F6E7CF", "#A8344A", "#5F9E95", "#E3A84A"

def square(kind):
    im = Image.new("RGB", (S, S)); d = ImageDraw.Draw(im)
    def bg(c): d.rectangle((0, 0, S, S), fill=c)
    def flower(x, y, s, c, mid):
        for i in range(5):
            a = i * math.tau / 5 - math.pi / 2
            d.ellipse((x + math.cos(a) * s - s * .72, y + math.sin(a) * s - s * .72, x + math.cos(a) * s + s * .72, y + math.sin(a) * s + s * .72), fill=c)
        d.ellipse((x - s * .55, y - s * .55, x + s * .55, y + s * .55), fill=mid)
    if kind == "sakura":
        bg(RED); flower(40, 40, 15, CREAM, GOLD); flower(104, 100, 18, CREAM, GOLD); flower(112, 30, 8, PINK, CREAM); flower(32, 112, 8, PINK, CREAM)
    elif kind == "wave":
        bg(TEAL)
        for j in range(8):
            y = j * 24; off = (j % 2) * 24
            for x in range(-48 + off, S + 48, 48):
                for k, c in ((24, CREAM), (19, TEAL), (13, CREAM), (8, TEAL), (3, CREAM)):
                    d.pieslice((x - k, y - k, x + k, y + k), 180, 360, fill=c)
    elif kind == "stripe":
        bg(CREAM)
        for x in range(10, S, 36): d.rectangle((x, 0, x + 12, S), fill=PINK); d.rectangle((x + 19, 0, x + 23, S), fill=RED)
    elif kind == "dots":
        bg(PINK)
        for j in range(5):
            for i in range(5):
                x, y = i * 36 + (j % 2) * 18, j * 36 + 6
                d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=CREAM)
    elif kind == "check":
        bg(CREAM)
        for x in range(0, S, 48): d.rectangle((x, 0, x + 23, S), fill="#E9B2A2")
        for y in range(0, S, 48):
            for x in range(0, S, 24): d.rectangle((x, y, x + 23, y + 23), fill="#C9584E" if (x // 24) % 2 == 0 else "#E9B2A2")
    elif kind == "rabbit":
        bg(ROSE)
        for x in (52, 92): d.ellipse((x - 13, 16, x + 13, 88), fill=CREAM); d.ellipse((x - 5, 28, x + 5, 70), fill=PINK)
        d.ellipse((30, 62, 114, 130), fill=CREAM)
        for x in (55, 89): d.ellipse((x - 6, 88, x + 6, 102), fill="#4A2A2A")
        d.polygon([(66, 104), (78, 104), (72, 112)], fill=RED)
        for x in (44, 100): d.ellipse((x - 9, 102, x + 9, 114), fill=PINK)
    elif kind == "asanoha":
        bg(GOLD)
        for x in range(0, S + 1, 72):
            for y in range(0, S + 1, 72):
                for dx, dy in ((36, 0), (36, 36), (0, 36), (-36, 36), (-36, 0), (-36, -36), (0, -36), (36, -36)): d.line((x, y, x + dx, y + dy), fill=CREAM, width=4)
        for x in range(0, S + 1, 36): d.line((x, 0, x, S), fill=CREAM, width=3)
    return im

kinds = ["sakura", "stripe", "wave", "dots", "rabbit", "check", "asanoha"]
q = Image.new("RGB", (NC * S, NR * S))
for j in range(NR):
    for i in range(NC):
        q.paste(square(kinds[(i + j * 3) % 7]), (i * S, j * S))
# seams: a soft hollow along each join, and running stitches just inside it
W, H = q.size
shade = Image.new("L", (W, H), 0); d = ImageDraw.Draw(shade)
for x in range(0, W + 1, S): d.line((x, 0, x, H), fill=150, width=14)
for y in range(0, H + 1, S): d.line((0, y, W, y), fill=150, width=14)
q.paste(Image.new("RGB", (W, H), "#6E2A30"), (0, 0), shade.filter(ImageFilter.GaussianBlur(7)))
d = ImageDraw.Draw(q)
for x in range(0, W + 1, S):
    for k in (-11, 11):
        for y in range(0, H, 22): d.line((x + k, y, x + k, y + 12), fill="#FFF6E4", width=4)
for y in range(0, H + 1, S):
    for k in (-11, 11):
        for x in range(0, W, 22): d.line((x, y + k, x + 12, y + k), fill="#FFF6E4", width=4)
# woven cotton
n = Image.effect_noise((W // 4, H // 4), 40).resize((W, H), Image.BICUBIC).convert("RGB")
q = Image.blend(q, Image.blend(q, n, .5), .2)
q.resize((W // 2, H // 2), Image.LANCZOS).save(OUT + "/quilt.png")

# ---- oak top, 1.00 x .72 m
W, H = 1536, 1106
t = Image.new("RGB", (W, H), "#C98E54"); d = ImageDraw.Draw(t)
for i in range(6):
    y0, y1 = i * H // 6, (i + 1) * H // 6
    base = [(205, 146, 88), (192, 132, 76), (212, 156, 96), (198, 138, 82)][i % 4]
    d.rectangle((0, y0, W, y1), fill=base)
    for k in range(26):
        y = r.uniform(y0 + 6, y1 - 6); ph = r.uniform(0, 6); a = r.uniform(2, 9)
        pts = [(x, y + a * math.sin(x / r.uniform(180, 182) + ph)) for x in range(0, W + 40, 40)]
        d.line(pts, fill=tuple(int(c * r.uniform(.78, .9)) for c in base), width=r.choice((2, 3, 3, 5)))
    d.line((0, y0, W, y0), fill="#8A5A32", width=4)
for x, y in ((420, 300), (1180, 830)):
    for k in range(5, 0, -1): d.ellipse((x - k * 9, y - k * 3.6, x + k * 9, y + k * 3.6), outline="#8F5C34", width=4)
t = t.filter(ImageFilter.GaussianBlur(.8)); d = ImageDraw.Draw(t)
d.arc((1070, 250, 1190, 370), 20, 320, fill="#A06A3E", width=7)      # an old mug ring
d.rounded_rectangle((18, 18, W - 18, H - 18), 60, outline="#E4B47C", width=8)
d.rectangle((0, 0, W - 1, H - 1), outline="#7A4A28", width=22)
t.save(OUT + "/top.png")

# ---- paperback cover, .106 x .15 m, both halves of the open book
for name in ("cover", "coverback"):
    W, H = 424, 600
    c = Image.new("RGB", (W, H), "#D2564C"); d = ImageDraw.Draw(c)
    d.rounded_rectangle((22, 22, W - 22, H - 22), 20, fill="#FBEBCB")
    if name == "cover":
        d.rectangle((22, 60, W - 22, 200), fill="#2F4C74")
        d.text((W / 2, 130), "NAP CAT", "#FBEBCB", font=ft("arialbd.ttf", 78), anchor="mm")
        d.ellipse((102, 300, 322, 510), fill="#E8A24A")
        d.polygon([(114, 350), (120, 250), (200, 315)], fill="#E8A24A"); d.polygon([(310, 350), (304, 250), (224, 315)], fill="#E8A24A")
        for x in (168, 256): d.arc((x - 28, 370, x + 28, 415), 200, 340, fill="#3A2418", width=12)
        d.ellipse((199, 420, 225, 440), fill="#3A2418")
    else:
        for y in (110, 170, 230, 290): d.line((70, y, W - 70, y), fill="#2F4C74", width=18)
        d.ellipse((150, 370, 274, 494), fill="#E8A24A")
    c.save(OUT + f"/{name}.png")

# ---- the lining on the turned back corner: cream flannel with small hearts
W, H = 1100, 440
c = Image.new("RGB", (W, H), "#EFD9B4"); d = ImageDraw.Draw(c)
for j in range(6):
    for i in range(13):
        x, y, s = i * 92 + (j % 2) * 46, j * 82 + 30, 13
        col = "#D9776C" if (i + j) % 3 else "#7FAFA2"
        d.ellipse((x - s * 1.5, y - s, x + 1, y + s * .5), fill=col); d.ellipse((x - 1, y - s, x + s * 1.5, y + s * .5), fill=col)
        d.polygon([(x - s * 1.42, y + 1), (x + s * 1.42, y + 1), (x, y + s * 1.7)], fill=col)
for y in (26, H - 26):
    for x in range(0, W, 34): d.line((x, y, x + 20, y), fill="#B4544E", width=7)
n = Image.effect_noise((W // 3, H // 3), 50).resize((W, H), Image.BICUBIC).convert("RGB")
Image.blend(c, Image.blend(c, n, .5), .3).save(OUT + "/lining.png")

tag = Image.new("RGB", (192, 128), "#F8F0DC"); d = ImageDraw.Draw(tag)
d.rectangle((0, 0, 191, 34), fill="#A8344A")
d.text((96, 78), "COSY", "#4A2A2A", font=ft("arialbd.ttf", 52), anchor="mm")
tag.save(OUT + "/tag.png")

# ---- inside of the mandarin peel: pale pith with fibres, the orange skin showing round the edge (bottom = middle of the fruit)
c = Image.new("RGB", (256, 256), "#F08A18"); d = ImageDraw.Draw(c)
d.rounded_rectangle((28, 22, 228, 300), 90, fill="#FFD593")
for k in range(70):
    x, y = r.uniform(40, 215), r.uniform(40, 250)
    d.line((128, 262, (128 + x) / 2 + r.uniform(-25, 25), (262 + y) / 2, x, y), fill="#FFF0CE", width=3)
c.filter(ImageFilter.GaussianBlur(1.2)).save(OUT + "/peel.png")
