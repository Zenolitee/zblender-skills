# Pictures for a prop

`<name>_art.py` lies beside the recipe and runs before it, in ordinary Python with Pillow. It gets the output folder as its argument. The recipe then uses the file name without `.png`.

```python
import sys, math, random
from PIL import Image, ImageDraw, ImageFilter
from fonts import ft            # ft(name, size): falls back to another bold font if this machine lacks one
OUT = sys.argv[1]
EN, HAND, SERIF = "arialbd.ttf", "segoeprb.ttf", "georgiab.ttf"   # for other scripts name a font that has them, e.g. "YuGothB.ttc"
def mid(d, x, y, text, size, colour, font=EN): d.text((x, y), text, colour, font=ft(font, size), anchor="mm")
def fit(d, x, y, text, size, colour, font, wide):     # shrinks until it fits
    while ft(font, size).getlength(text) > wide: size -= 2
    mid(d, x, y, text, size, colour, font)

im = Image.new("RGB", (768, 512), "#F6EFE0"); d = ImageDraw.Draw(im)      # a label for pic(): same proportions as the part it covers
d.rectangle((0, 0, 768, 120), fill="#B8322C"); fit(d, 384, 60, "MOSS BAKERY", 84, "#FFF8EA", EN, 700)
im.save(OUT + "/label.png")

im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0)); d = ImageDraw.Draw(im)  # a face or patch for decal(): transparent background
d.ellipse((300, 420, 720, 800), fill="#F6E8D0"); im.save(OUT + "/face.png")
```

- **Match the proportions.** A part .24 wide and .16 high needs a 3:2 picture, or the print is stretched.
- **Bold.** Players usually see props at 100 to 300 pixels. Strokes thinner than 1/40 of the picture vanish; small text only needs to look like text.
- **Keep off the edge.** Leave a 4 % margin.
- **Designed, not typed.** A coloured band, a border, one simple drawing, a big word and a small one. Two or three colours.
- **Original names only.** No real brands. Invent shops and makers that fit the project's world.
- **Not too clean.** Slight unevenness of the paper colour helps: paste a small random noise picture, enlarged with BICUBIC, at about 4 %.
- Work at 512 to 1024 px, or draw at double size and shrink with LANCZOS for clean curves.
