import sys, random
from PIL import Image, ImageDraw
from fonts import ft as font
OUT = sys.argv[1]
EN, HAND = "arialbd.ttf", "segoeprb.ttf"
INK, CORAL, CREAM = "#35304A", "#C8404C", "#FFF8EA"
def ft(f, s): return font(f, s)
def mid(d, x, y, t, s, c, f=EN, wide=None):
    while wide and ft(f, s).getlength(t) > wide: s -= 2
    d.text((x, y), t, c, font=ft(f, s), anchor="mm")
def new(w, h, c): im = Image.new("RGB", (w, h), c); return im, ImageDraw.Draw(im)
def save(im, n): im.save(f"{OUT}/{n}.png")

def key(n, text, bg, fg, w=256, h=256, size=170, f=EN):   # upright for the cashier, who stands at +Y
    im, d = new(w, h, bg); mid(d, w / 2, h / 2 - 4, text, size, fg, f, w * .84); save(im.rotate(180), n)
for i, t in enumerate(("7", "8", "9", "4", "5", "6", "1", "2", "3", "0", "00", ".")): key(f"num{i}", t, CREAM, INK, size=190 if len(t) < 2 else 140)
DEPT = [("BREAD", "#F2B53C"), ("DRINK", "#5FA8DC"), ("SWEET", "#F08CA8"), ("GOODS", "#6CBB80"), ("BOOKS", "#A886C8"), ("PLANT", "#F2846A"), ("PENS", "#5CC2BE"), ("LUNCH", "#C79A62")]
for i, (t, c) in enumerate(DEPT): key(f"dept{i}", t, c, "#FFFFFF" if i != 0 else INK, 320, 270, 150)
for i, t in enumerate(("SALE", "BACK", "×", "SLIP")): key(f"fn{i}", t, "#D9D6E0", INK, 256, 220, 110)
key("clear", "C", "#F2B53C", INK)
key("sub", "SUB", "#5FA8DC", "#FFFFFF", 320, 270, 140)
key("total", "TOTAL", CORAL, "#FFFFFF", 320, 560, 140)

# the cashier's screen
im, d = new(1024, 600, "#DCF1F4")
d.rectangle((0, 0, 1024, 100), fill="#2F6F8F"); mid(d, 270, 50, "CORNER SHOP  01", 52, CREAM, EN, 500); mid(d, 870, 50, "16:42", 56, CREAM, EN)
for i, (n, p) in enumerate((("Melon bun", "$1.80"), ("Berry milk", "$1.40"), ("Candy", "$1.00"))):
    y = 170 + i * 92; d.text((60, y), n, INK, font=ft(EN, 62), anchor="lm"); d.text((960, y), p, INK, font=ft(EN, 66), anchor="rm"); d.line((50, y + 46, 974, y + 46), fill="#9CC4CE", width=6)
d.rounded_rectangle((40, 450, 984, 570), 30, fill=CORAL); d.text((80, 510), "TOTAL", "#FFFFFF", font=ft(EN, 76), anchor="lm"); d.text((940, 510), "$4.20", "#FFFFFF", font=ft(EN, 100), anchor="rm")
save(im, "screen")

# the customer's display: green segments
im, d = new(1024, 384, "#14231F")
SEG = {"4": "fgbc", "2": "abged", "0": "abcdef"}
def seven(x, y, w, h, t, c, on):
    pts = {"a": ((0, 0), (w, 0)), "b": ((w, 0), (w, h / 2)), "c": ((w, h / 2), (w, h)), "d": ((0, h), (w, h)), "e": ((0, h / 2), (0, h)), "f": ((0, 0), (0, h / 2)), "g": ((0, h / 2), (w, h / 2))}
    for k in on:
        (a, b), (e, g) = pts[k]; d.line((x + a, y + b, x + e, y + g), fill=c, width=t)
for i, ch in enumerate("420"):
    x = 450 + i * 180; seven(x, 80, 110, 230, 34, "#1F3A31", "abcdefg"); seven(x, 80, 110, 230, 34, "#8CFFB4", SEG[ch])
mid(d, 200, 130, "TOTAL", 96, "#8CFFB4"); mid(d, 290, 270, "$", 170, "#8CFFB4", EN); d.ellipse((571, 292, 599, 320), fill="#8CFFB4")
save(im, "display")
im, d = new(768, 384, "#14231F")
for i, ch in enumerate("420"):
    x = 270 + i * 160; seven(x, 72, 100, 240, 34, "#8CFFB4", SEG[ch])
mid(d, 130, 192, "$", 210, "#8CFFB4", EN); d.ellipse((376, 288, 404, 316), fill="#8CFFB4"); save(im, "display_back")

# name plate on the customer side  (.25 x .086)
im, d = new(1160, 400, CREAM)
d.rounded_rectangle((18, 18, 1142, 382), 50, outline=CORAL, width=22)
def flower(x, y, r, c):
    for k in range(5):
        import math; a = k / 5 * math.tau - math.pi / 2; d.ellipse((x + math.cos(a) * r - r * .66, y + math.sin(a) * r - r * .66, x + math.cos(a) * r + r * .66, y + math.sin(a) * r + r * .66), fill=c)
    d.ellipse((x - r * .55, y - r * .55, x + r * .55, y + r * .55), fill="#F2B53C")
flower(150, 200, 58, "#F08CA8"); flower(1010, 200, 58, "#F08CA8")
mid(d, 580, 150, "WELCOME!", 130, CORAL, EN, 680); mid(d, 580, 290, "CORNER SHOP", 74, INK)
save(im, "nameplate")

im, d = new(640, 160, "#D7DBE2"); d.rounded_rectangle((8, 8, 632, 152), 24, outline=INK, width=10); mid(d, 320, 80, "CORNER  ER-420", 66, INK, EN, 580); save(im, "maker")

im, d = new(384, 900, "#FFFCF4")
mid(d, 192, 70, "CORNER SHOP", 46, INK, EN, 330); d.line((30, 130, 354, 130), fill=INK, width=8)
for i, (n, p) in enumerate((("Melon bun", "1.80"), ("Berry milk", "1.40"), ("Candy", "1.00"))):
    y = 200 + i * 90; d.text((28, y), n, INK, font=ft(EN, 36), anchor="lm"); d.text((356, y), p, INK, font=ft(EN, 40), anchor="rm")
d.line((30, 470, 354, 470), fill=INK, width=8); d.text((28, 540), "TOTAL", INK, font=ft(EN, 48), anchor="lm"); d.text((356, 540), "$4.20", INK, font=ft(EN, 66), anchor="rm")
mid(d, 192, 650, "THANK YOU", 52, CORAL)
x = 50
r = random.Random(3)
while x < 330:
    w = r.choice((5, 9, 14)); d.rectangle((x, 730, x + w, 840), fill=INK); x += w + r.choice((6, 10))
save(im, "receipt"); save(im.transpose(Image.FLIP_LEFT_RIGHT), "receipt_back")

# hand written card taped to the side  (.12 x .09)
im, d = new(640, 480, "#FFF6DC")
d.rectangle((0, 0, 640, 130), fill="#5CC2BE"); mid(d, 320, 66, "TODAY'S PICK", 66, "#FFFFFF", EN, 560)
mid(d, 320, 240, "Melon bun", 100, INK, HAND, 580); mid(d, 320, 385, "$1.80", 110, CORAL, HAND)
save(im, "note")

im, d = new(384, 384, "#FFE36E"); mid(d, 192, 130, "COUNT", 86, INK); mid(d, 192, 260, "CHANGE!", 78, CORAL); save(im.rotate(0), "sticky")
im, d = new(256, 384, "#FFF6DC"); d.ellipse((98, 26, 158, 86), fill="#8A7A66"); mid(d, 128, 190, "TILL", 86, INK); mid(d, 128, 310, "KEY", 90, CORAL); save(im, "tag")

# lucky cat: face (transparent) and the gold coin it holds
im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for s in (-1, 1):
    x = 512 + s * 220
    d.ellipse((x - 95, 360, x + 95, 570), fill="#2A2233"); d.ellipse((x - 55, 385, x + 5, 445), fill="#FFFFFF")
    d.ellipse((x + s * 90 - 110, 590, x + s * 90 + 110, 720), fill="#F5A0A8")
    for k in (-1, 0, 1): d.line((512 + s * 300, 650 + k * 60, 512 + s * 500, 630 + k * 100), fill="#4A3C50", width=20)
d.polygon([(470, 590), (554, 590), (512, 640)], fill="#D9606C")
d.arc((420, 600, 514, 720), 0, 165, fill="#4A2C3A", width=24); d.arc((510, 600, 604, 720), 15, 180, fill="#4A2C3A", width=24)
save(im, "catface")
im, d = new(384, 512, "#E8B83C"); d.ellipse((24, 24, 360, 488), outline="#8A5A14", width=18)
mid(d, 192, 180, "GOOD", 100, "#6A3E0C"); mid(d, 192, 340, "LUCK", 100, "#6A3E0C"); save(im, "koban")

for n, t, c, dk in (("500", "500", "#E9D9A0", "#7A6420"), ("100", "100", "#E4E7EC", "#565C68"), ("10", "10", "#E3A070", "#6E3416"), ("5", "5", "#F0CC6A", "#76560E"), ("1", "1", "#F4F5F7", "#666C76")):
    im, d = new(256, 256, c); d.ellipse((12, 12, 244, 244), outline=dk, width=14)
    mid(d, 128, 74 if n == "5" else 128, t, 120 if len(t) > 2 else 140, dk, EN)
    if n == "5": mid(d, 128, 196, "¢", 70, dk)
    save(im, "coin" + n)
