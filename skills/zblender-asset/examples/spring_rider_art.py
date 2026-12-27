import sys, math, random
from PIL import Image, ImageDraw, ImageFilter
from fonts import ft as font
OUT = sys.argv[1]
def ft(s): return font("arialbd.ttf", s)
CLEAR = (0, 0, 0, 0); INK = "#1E1D24"


def area(x0, z0, x1, z1, px=1024):
    """Picture for a decal over (x0, z0, x1, z1): returns image, draw, metres->pixel, metres->pixel length."""
    k = px / max(x1 - x0, z1 - z0); im = Image.new("RGBA", (round((x1 - x0) * k), round((z1 - z0) * k)), CLEAR)
    return im, ImageDraw.Draw(im), lambda x, z: ((x - x0) * k, (z1 - z) * k), lambda m: m * k


def oval(im, c, w, h, turn, colour):
    w, h = int(w), int(h); o = Image.new("RGBA", (w * 4, h * 4), CLEAR); ImageDraw.Draw(o).ellipse((0, 0, w * 4 - 1, h * 4 - 1), fill=colour)
    o = o.resize((w, h), Image.LANCZOS).rotate(turn, Image.BICUBIC, expand=True); im.alpha_composite(o, (int(c[0] - o.width / 2), int(c[1] - o.height / 2)))


# face
im, d, P, L = area(-.22, .60, .22, 1.0)
for s in (-1, 1):
    oval(im, P(s * .088, .820), L(.092), L(.128), s * 33, INK)
    oval(im, P(s * .132, .748), L(.052), L(.030), s * 8, (244, 128, 140, 170))
# mouth: a short stem under the nose and two soft curves
w = int(L(.0065))
d.line([P(0, .762), P(0, .738)], INK, w)
for s in (-1, 1):
    pts = [P(s * (.042 * t), .738 - .016 * math.sin(math.pi * t * .85)) for t in [i / 16 for i in range(17)]]
    d.line(pts, INK, w, joint="curve")
# tongue
oval(im, P(.0, .712), L(.030), L(.022), 0, "#E9707F")
# a sticking plaster a child put on its forehead
b = Image.new("RGBA", (int(L(.088)), int(L(.032))), CLEAR); e = ImageDraw.Draw(b)
e.rounded_rectangle((0, 0, b.width - 1, b.height - 1), b.height / 2, fill="#E9B27C", outline="#B87C4A", width=3)
e.rounded_rectangle((b.width * .33, 3, b.width * .67, b.height - 4), 5, fill="#F6D9B2")
for x in (.12, .2, .8, .88):
    for y in (.3, .7): e.ellipse((b.width * x - 3, b.height * y - 3, b.width * x + 3, b.height * y + 3), fill="#B87C4A")
b = b.rotate(-28, Image.BICUBIC, expand=True); c = P(.075, .918); im.alpha_composite(b, (int(c[0] - b.width / 2), int(c[1] - b.height / 2)))
im.save(OUT + "/panda_face.png")


def paw(name, box, cx, cz, size):
    im, d, P, L = area(*box)
    for s in (-1, 1):
        oval(im, P(s * cx, cz - .12 * size), L(size * .92), L(size * .72), 0, "#F29AA6")
        for i, (dx, dz) in enumerate(((-.50, .34), (-.19, .55), (.19, .55), (.50, .34))):
            oval(im, P(s * cx + dx * size, cz + dz * size), L(size * .27), L(size * .31), -dx * 40, "#F29AA6")
    im.save(OUT + "/" + name + ".png")


paw("panda_hands", (-.28, .36, .28, .66), .168, .462, .064)
paw("panda_feet", (-.30, .34, .30, .60), .190, .455, .074)

# flank sticker (side view): a yellow star badge
im = Image.new("RGBA", (512, 512), CLEAR); d = ImageDraw.Draw(im)
def star(r, c): d.polygon([(256 + math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * .55), 262 - math.cos(i * math.pi / 5) * (r if i % 2 == 0 else r * .55)) for i in range(10)], fill=c)
star(250, "#FFFFFF"); star(222, "#F2B21E")
d.text((256, 300), "4", "#8A3A12", font=ft(150), anchor="mm"); d.text((256, 190), "NO.", "#8A3A12", font=ft(52), anchor="mm")
im.save(OUT + "/panda_star.png")

# plate on the ground plate, 2:1
im = Image.new("RGB", (1024, 512), "#F3EEDC"); d = ImageDraw.Draw(im)
d.rounded_rectangle((14, 14, 1009, 497), 40, outline="#2C5E8F", width=18)
d.rectangle((24, 24, 999, 170), fill="#2C5E8F")
d.text((512, 98), "PLAY PARK", "#FFFFFF", font=ft(104), anchor="mm")
d.text((512, 278), "AGES 3-6", "#C4342B", font=ft(150), anchor="mm")
d.text((512, 420), "ONE RIDER ONLY", "#2A2A30", font=ft(84), anchor="mm")
im.save(OUT + "/panda_plate.png")

# neckerchief: green gingham
im = Image.new("RGB", (512, 512), "#F4F6EA"); d = ImageDraw.Draw(im, "RGBA")
for i in range(0, 512, 64):
    d.rectangle((i, 0, i + 31, 511), fill=(46, 140, 96, 150)); d.rectangle((0, i, 511, i + 31), fill=(46, 140, 96, 150))
im.save(OUT + "/panda_gingham.png")

# one bamboo leaf, tip up
im = Image.new("RGB", (256, 1024), "#5E9C38"); d = ImageDraw.Draw(im)
for y in range(1024): d.line((0, y, 255, y), (int(64 + 60 * (1 - y / 1023)), int(128 + 56 * (1 - y / 1023)), int(44 + 16 * (1 - y / 1023))))
for x in (40, 76, 180, 216): d.line((x, 1023, 128 + (x - 128) * .5, 60), "#84B64C", 5)
d.line((128, 1023, 128, 0), "#C4DC7A", 16)
d.line((4, 1023, 4, 0), "#A5C45E", 8); d.line((251, 1023, 251, 0), "#A5C45E", 8)
im.save(OUT + "/panda_leaf.png")
