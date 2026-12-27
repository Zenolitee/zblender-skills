import sys, math, random
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; r = random.Random(2)

# crest on the lock plate (.12 x .13): a shield, a star and the keyhole
im = Image.new("RGB", (480, 520), "#D9A93C"); d = ImageDraw.Draw(im)
d.rounded_rectangle((18, 18, 461, 501), 50, outline="#7A5214", width=20)
shield = [(90, 90), (390, 90), (390, 270), (240, 440), (90, 270)]
d.polygon(shield, fill="#8E1F2C"); d.line(shield + shield[:1], fill="#5A3A0C", width=18, joint="curve")
d.polygon([(240 + math.sin(i * math.pi / 5) * (78 if i % 2 == 0 else 32), 175 - math.cos(i * math.pi / 5) * (78 if i % 2 == 0 else 32)) for i in range(10)], fill="#F6D26A")
d.ellipse((206, 262, 274, 330), fill="#1B1210"); d.polygon([(226, 310), (254, 310), (270, 392), (210, 392)], fill="#1B1210")
im.save(OUT + "/crest.png")

# the map on the tag (.085 x .11)
W, H = 340, 440
im = Image.new("RGB", (W, H), "#E8D2A0"); d = ImageDraw.Draw(im)
n = Image.effect_noise((W // 8, H // 8), 70).resize((W, H), Image.BICUBIC).convert("RGB")
im = Image.blend(im, n, .14); d = ImageDraw.Draw(im)
d.ellipse((150, 8, 190, 48), fill="#3A2416")
coast = [(50, 100), (170, 70), (285, 120), (260, 220), (300, 320), (190, 390), (70, 340), (90, 230)]
d.line(coast + coast[:1], fill="#6A4424", width=10, joint="curve")
for k in range(9):
    x, y = 95 + k * 17 + 24 * math.sin(k), 310 - k * 18
    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill="#8A2A1E")
for a, b in ((-1, -1), (1, -1)): d.line((230 + a * 34, 140 + b * 34, 230 - a * 34, 140 - b * 34), fill="#B02A22", width=18)
for x, y in ((120, 160), (150, 190), (210, 300)): d.line((x - 24, y + 14, x, y - 18, x + 24, y + 14), fill="#6A4424", width=8, joint="curve")
im.filter(ImageFilter.GaussianBlur(.6)).save(OUT + "/map.png")
