import sys, math, random
from PIL import Image, ImageDraw, ImageFilter
from fonts import ft as font
OUT = sys.argv[1]
def ft(size): return font("arialbd.ttf", size)
r = random.Random(4)

def noisy(im, amount=.1, cell=24):
    """soft unevenness, so no colour is dead flat"""
    w, h = im.size; n = Image.new("L", (w // cell + 1, h // cell + 1)); n.putdata([r.randrange(256) for _ in range(n.width * n.height)])
    n = n.resize((w, h), Image.BICUBIC)
    return Image.composite(Image.blend(im, Image.new("RGB", im.size, "#000000"), amount), Image.blend(im, Image.new("RGB", im.size, "#FFFFFF"), amount * .5), n)

# ---- the bowl, wrapped round: top row is the lip, bottom row the foot; the middle column is the front
W, H = 2048, 288; Z = .119
def y(z): return int(H * (1 - z / Z))
im = Image.new("RGB", (W, H), "#24406B"); d = ImageDraw.Draw(im)
for row in range(3):                                         # blue-on-blue waves low down
    zz = y(.012) - row * 17
    for i in range(-1, 46):
        cx = i * 48 + (row % 2) * 24
        for k in (24, 16, 8): d.arc((cx - k, zz - k, cx + k, zz + k), 180, 360, "#5E82B4", 3)
def sun(cx):
    cz = y(.073)
    for i in range(13):
        a = math.pi + i / 12 * math.pi
        d.line((cx + math.cos(a) * 52, cz + math.sin(a) * 52, cx + math.cos(a) * 68, cz + math.sin(a) * 68), "#F2B53A", 9)
    d.pieslice((cx - 42, cz - 42, cx + 42, cz + 42), 180, 360, "#E8402F")
    d.line((cx - 100, cz + 3, cx + 100, cz + 3), "#F6E7C4", 7)
    d.text((cx, cz + 38), "SUNNY", "#FFF6DC", font=ft(48), anchor="mm", stroke_width=1, stroke_fill="#FFF6DC")
for x in (W // 2, 0, W): sun(x)
for x in (W // 4, 3 * W // 4):                               # a small noodle swirl at each side
    cz = y(.057)
    d.ellipse((x - 52, cz - 52, x + 52, cz + 52), outline="#F6E7C4", width=9)
    pts = [(x + math.cos(t * .32) * t * .55, cz + math.sin(t * .32) * t * .55) for t in range(70)]
    d.line(pts, "#F6E7C4", 9, joint="curve")
d.rectangle((0, 0, W, y(.0925)), fill="#F6E7C4")              # cream band with the red key pattern
d.rectangle((0, y(.0945), W, y(.0915)), fill="#C8302A")
top, bot = y(.112), y(.098); s = (bot - top) / 4
for i in range(W // 48 + 1):
    x = i * (W / 42)
    path = [(0, 4), (0, 0), (4, 0), (4, 3), (2, 3), (2, 2), (3, 2), (3, 1), (1, 1), (1, 4), (5.5, 4)]
    d.line([(x + a * s * 1.0, top + b * s) for a, b in path], "#C8302A", 6)
d.rectangle((0, 0, W, y(.1135)), fill="#E2A93B")              # gold lip
d.rectangle((0, y(.1135), W, y(.1122)), fill="#C8302A")
d.rectangle((0, y(.005), W, H), fill="#E8D8B8")               # bare foot
noisy(im, .06, 20).save(OUT + "/bowl.png")

# ---- broth, seen from above (disc fills the picture)
S = 1024; im = Image.new("RGB", (S, S), "#8E3E10"); d = ImageDraw.Draw(im)
for k in range(60, 0, -1):
    t = k / 60; c = (int(232 - 90 * t ** 3), int(146 - 82 * t ** 2), int(40 - 26 * t))
    rr = S / 2 * t; d.ellipse((S / 2 - rr, S / 2 - rr, S / 2 + rr, S / 2 + rr), fill=c)
def haze(colour, n, size, alpha):
    global im
    m = Image.new("L", (S, S), 0); q = ImageDraw.Draw(m)
    for _ in range(n):
        a, rr = r.uniform(0, 7), S * .46 * r.random() ** .5; x, yy = S / 2 + math.cos(a) * rr, S / 2 + math.sin(a) * rr; k = r.uniform(.5, 1) * size
        q.ellipse((x - k, yy - k * .6, x + k, yy + k * .6), fill=alpha)
    im = Image.composite(Image.new("RGB", (S, S), colour), im, m.filter(ImageFilter.GaussianBlur(size * .35)))
haze("#F6B94A", 46, 70, 170); haze("#C2461A", 22, 55, 190); haze("#FFD77A", 20, 40, 150)
d = ImageDraw.Draw(im, "RGBA")
for _ in range(420):                                         # beads of oil
    a, rr = r.uniform(0, 7), S * .47 * r.random() ** .4; x, yy = S / 2 + math.cos(a) * rr, S / 2 + math.sin(a) * rr; k = r.choice((4, 5, 6, 8, 8, 11, 15, 22)) * r.uniform(.8, 1.2)
    red = r.random() < .22
    d.ellipse((x - k, yy - k, x + k, yy + k), fill=(214, 60, 12, 150) if red else (255, 196, 60, 120), outline=(255, 226, 140, 220), width=2)
    d.ellipse((x - k * .5, yy - k * .55, x - k * .1, yy - k * .2), fill=(255, 250, 220, 235))
for _ in range(130):                                         # sesame
    a, rr = r.uniform(0, 7), S * .45 * r.random() ** .5; x, yy = S / 2 + math.cos(a) * rr, S / 2 + math.sin(a) * rr; t = r.uniform(0, 3.14)
    c, s_ = math.cos(t) * 7, math.sin(t) * 7
    d.line((x - c, yy - s_, x + c, yy + s_), (255, 236, 184, 255), 7)
for _ in range(900):                                         # foam at the wall
    a = r.uniform(0, 7); rr = S * (.5 - r.random() ** 2 * .05); x, yy = S / 2 + math.cos(a) * rr, S / 2 + math.sin(a) * rr; k = r.uniform(2, 6)
    d.ellipse((x - k, yy - k, x + k, yy + k), fill=(248, 206, 130, 190))
im.save(OUT + "/broth.png")

# ---- the nest of noodles under the loose ones
S = 768; im = Image.new("RGB", (S, S), "#C4821F"); d = ImageDraw.Draw(im)
for i in range(64):
    y0 = r.uniform(-40, S + 40); ph = r.uniform(0, 7); c = r.choice(("#FFDD78", "#F6C450", "#FFE894", "#E9B03C"))
    pts = [(x, y0 + .12 * (x - S / 2) + 14 * math.sin(x / 23 + ph) + 30 * math.sin(x / 210 + ph)) for x in range(-20, S + 21, 8)]
    d.line([(x, yy + 12) for x, yy in pts], "#B8761C", 17, joint="curve"); d.line(pts, c, 17, joint="curve"); d.line([(x, yy - 4) for x, yy in pts], "#FFF4C4", 4, joint="curve")
im.save(OUT + "/nest.png")

# ---- chashu: rolled pork belly, sliced; the same wobbly outline as the mesh (see wob in the recipe)
def pork(a): return 1 + .055 * math.sin(2 * a + 1) + .03 * math.sin(5 * a)
S = 768
def P(a, f): q = S / 2 * f * pork(a) / 1.07; return (S / 2 + math.cos(a) * q, S / 2 - math.sin(a) * q)
def ring(f): return [P(i / 160 * math.tau, f) for i in range(160)]
# pink-tan meat in bundles, soft ivory fat that melts into it, a fat cap along one side, soy crust
for slice_, turn in (("chashu", 0.0), ("chashu2", 2.6)):
    meat = Image.new("RGB", (S, S), "#BF735A"); d = ImageDraw.Draw(meat)
    for _ in range(45):                                      # bundles of muscle
        x, yy = r.uniform(60, S - 60), r.uniform(60, S - 60); k = r.uniform(24, 62)
        d.ellipse((x - k, yy - k * .65, x + k, yy + k * .65), fill=r.choice(("#A85C44", "#CC8A70", "#B06248", "#C67E64")))
    meat = meat.filter(ImageFilter.GaussianBlur(11))
    fats = Image.new("L", (S, S), 0); q = ImageDraw.Draw(fats)
    def layer(a0, turns, f0, f1, wide, ink, q=q):            # one layer of the roll: a long even ribbon, thinning only at its ends
        for i in range(260):
            t = i / 259; a = turn + a0 + turns * math.tau * t; x, yy = P(a, f0 + (f1 - f0) * t + .022 * math.sin(t * 19 + a0))
            k = wide / 2 * min(1, .25 + 4 * min(t, 1 - t)) * (1 + .18 * math.sin(t * 29)); q.ellipse((x - k, yy - k, x + k, yy + k), fill=ink)
    layer(.4, 1.55, .72, .16, 44, 255)                        # the fat that was rolled in
    layer(3.4, .42, .80, .74, 62, 255)                        # fat cap on the outside
    layer(2.0, .85, .52, .30, 16, 200); layer(5.0, .5, .66, .54, 14, 200)   # thin streaks in the meat
    meat = Image.composite(Image.new("RGB", (S, S), "#F0D2AE"), meat, fats.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(meat)
    for _ in range(240):                                     # fibres
        a = r.uniform(0, 7); x, yy = P(a, r.uniform(0, .84)); k = r.uniform(6, 20); t = a + 1.57 + r.uniform(-.4, .4)
        if meat.getpixel((int(x), int(yy)))[1] < 185: d.line((x, yy, x + k * math.cos(t), yy - k * math.sin(t)), r.choice(("#D9A486", "#9C5638")), 4)
    sear = Image.new("L", (S, S), 0); q = ImageDraw.Draw(sear)
    for _ in range(22):                                      # soy and torch marks
        a = r.uniform(0, 7); x, yy = P(a, r.uniform(.45, .95)); k = r.uniform(20, 52)
        q.ellipse((x - k, yy - k * .7, x + k, yy + k * .7), fill=r.randrange(80, 190))
    meat = Image.composite(Image.new("RGB", (S, S), "#8C3A0A"), meat, sear.filter(ImageFilter.GaussianBlur(15)))
    im = Image.new("RGB", (S, S), "#64290A"); d = ImageDraw.Draw(im); d.polygon(ring(.97), fill="#86380C"); d.polygon(ring(.91), fill="#B4621F")
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon(ring(.86), fill=255)
    im.paste(meat, (0, 0), m.filter(ImageFilter.GaussianBlur(9)))
    im.save(OUT + "/" + slice_ + ".png")

# ---- egg, cut side up (the oval fills the picture)
S = 512; im = Image.new("RGB", (S, S), "#C98E4E"); d = ImageDraw.Draw(im)
d.ellipse((8, 8, S - 8, S - 8), fill="#E9C48E"); d.ellipse((26, 26, S - 26, S - 26), fill="#FFF7E6")
d.ellipse((112, 118, S - 112, S - 118), fill="#FFD34A")
for k in range(30, 0, -1):
    t = k / 30; rx, ry = 122 * t, 116 * t
    d.ellipse((S / 2 - rx, S / 2 - ry, S / 2 + rx, S / 2 + ry), fill=(int(228 + 22 * t), int(84 + 100 * t ** 2), int(6 + 20 * t)))
d.ellipse((208, 226, 300, 300), fill="#F06A08")
d = ImageDraw.Draw(im, "RGBA")
d.ellipse((176, 164, 232, 196), fill=(255, 250, 225, 235)); d.ellipse((240, 174, 260, 190), fill=(255, 250, 225, 215))
im.filter(ImageFilter.GaussianBlur(1.5)).save(OUT + "/egg.png")

# ---- narutomaki
S = 384; im = Image.new("RGB", (S, S), "#F2E2D2"); d = ImageDraw.Draw(im)
d.ellipse((14, 14, S - 14, S - 14), fill="#FFFAF2")
pts = [(S / 2 + math.cos(t * .14) * (14 + t * 1.02), S / 2 + math.sin(t * .14) * (14 + t * 1.02)) for t in range(118)]
d.line(pts, "#F0447A", 30, joint="curve")
im.save(OUT + "/naruto.png")

# ---- nori: dark, crinkled, green where the light catches
S = 512; im = Image.new("RGB", (S, S), "#1D3A24"); d = ImageDraw.Draw(im)
for _ in range(2600):
    x, yy = r.uniform(0, S), r.uniform(0, S); t = r.uniform(-.5, .5); k = r.uniform(6, 22)
    d.line((x, yy, x + k * math.cos(t), yy + k * math.sin(t)), r.choice(("#2C5230", "#122A18", "#3D6436", "#24462A", "#4E7440")), r.randrange(2, 6))
noisy(im, .2, 40).save(OUT + "/nori.png")
