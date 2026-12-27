"""A font that exists on this machine: ft("arialbd.ttf", 40). Falls back to DejaVu, Liberation, Helvetica, then Pillow's own."""
from PIL import ImageFont


def ft(name, size):
    for f in (name, "C:/Windows/Fonts/" + name, "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try: return ImageFont.truetype(f, int(size))
        except OSError: pass
    return ImageFont.load_default(int(size))
