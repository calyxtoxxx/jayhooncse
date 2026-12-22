"""Create two flat, tileable garment swatches for the real Comfy Tatami run."""
from PIL import Image, ImageDraw, ImageFilter
import math, random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "materials" / "tatami" / "inputs"
OUT.mkdir(parents=True, exist_ok=True)


def noise_field(size, seed, amp=1.0):
    rnd = random.Random(seed)
    small = Image.new("L", (size // 8, size // 8))
    small.putdata([int(max(0, min(255, 128 + rnd.gauss(0, 28 * amp)))) for _ in range((size // 8) ** 2)])
    return small.resize((size, size), Image.Resampling.BICUBIC)


def plaid(size=1024):
    # Scarlet / oxblood tartan with charcoal and warm ivory overchecks.
    base = Image.new("RGB", (size, size), (128, 15, 31))
    px = base.load()
    nf = noise_field(size, 5, 0.8).load()
    lo = 224  # tile: 4 repeats of 56... use 16 bands of 64
    period = 256
    for y in range(size):
        for x in range(size):
            # woven colour blocks
            u = (x % period) / period
            v = (y % period) / period
            r, g, b = 121, 16, 34
            # broad oxblood/charcoal grounds
            if 0.00 <= u < 0.28 or 0.59 <= u < 0.72:
                r, g, b = (42, 30, 43) if 0.0 <= u < 0.19 else (70, 24, 40)
            if 0.00 <= v < 0.28 or 0.59 <= v < 0.72:
                r, g, b = tuple(int(c * 0.42) for c in (r, g, b))
                r += 8; g += 4; b += 8
            # red mid stripes crossing
            if 0.305 <= u < 0.385 or 0.77 <= u < 0.835:
                r = min(255, r + 86); g += 9; b += 14
            if 0.305 <= v < 0.385 or 0.77 <= v < 0.835:
                r = min(255, r + 66); g += 8; b += 10
            # twin ivory/beige overcheck pin stripes
            if 0.448 <= u < 0.468 or 0.484 <= u < 0.504 or 0.89 <= u < 0.902:
                r, g, b = (212, 198, 171) if r < 150 else (228, 211, 180)
            if 0.448 <= v < 0.468 or 0.484 <= v < 0.504 or 0.89 <= v < 0.902:
                r = min(255, int(r * 0.78 + 66)); g = min(255, int(g * 0.78 + 50)); b = min(255, int(b * 0.78 + 44))
            # twill weave diagonal micro contrast, seamless because period 8 divides 1024
            tw = 1.0 + 0.11 * (((x + y) % 8) / 7.0 - 0.5)
            gr = (nf[x, y] - 128) * 0.10
            px[x, y] = (max(0, min(255, int(r * tw + gr))), max(0, min(255, int(g * tw + gr * 0.5))), max(0, min(255, int(b * tw + gr * 0.5))))
    # fine thread lines
    d = ImageDraw.Draw(base, "RGBA")
    for i in range(0, size, 4):
        d.line((0, i, size, i), fill=(255, 235, 225, 10), width=1)
    for i in range(0, size, 4):
        d.line((i, 0, i, size), fill=(20, 5, 10, 14), width=1)
    return base


def brocade(size=1024):
    # Royal raspberry silk damask / brocade, repeat motif of stylised crown-fleur / palmette.
    base = Image.new("RGB", (size, size), (133, 8, 52))
    px = base.load()
    nf = noise_field(size, 11, 0.9).load()
    for y in range(size):
        for x in range(size):
            # satin sheen gradient + fine diagonal weave
            sheen = 0.5 + 0.5 * math.sin((x * 2 + y) * 2 * math.pi / size * 2)
            tw = (((x - y) % 6) / 5.0 - 0.5) * 12
            px[x, y] = (max(0, min(255, int(139 + sheen * 15 + tw + (nf[x, y] - 128) * 0.12))), max(0, min(255, int(8 + sheen * 8 + tw * 0.25 + (nf[x, y] - 128) * 0.04))), max(0, min(255, int(58 + sheen * 9 + tw * 0.4 + (nf[x, y] - 128) * 0.06))))
    # gold-thread patterned overlay on separate layer, repeated 4x4.
    tile = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    gold = (231, 165, 86, 146)
    light = (255, 210, 138, 180)
    # diamond lattice
    for off in range(-256, 512, 128):
        d.line((off, 0, off + 256, 256), fill=(201, 114, 89, 48), width=2)
        d.line((off, 256, off + 256, 0), fill=(201, 114, 89, 48), width=2)
    # central fleur / crowned heart motif
    cx, cy = 128, 140
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        ex, ey = cx + math.cos(a) * 46, cy + math.sin(a) * 58
        d.ellipse((ex - 17, ey - 23, ex + 17, ey + 23), outline=gold, width=4)
    d.ellipse((cx - 23, cy - 28, cx + 23, cy + 28), outline=light, width=4)
    d.ellipse((cx - 8, cy - 10, cx + 8, cy + 10), fill=(255, 199, 107, 122))
    # crown points above
    for dx in (-41, -21, 0, 21, 41):
        top = cy - 79 - (22 if dx == 0 else 9)
        d.line((cx + dx * 0.68, cy - 32, cx + dx, top), fill=light, width=4)
        d.ellipse((cx + dx - 4, top - 4, cx + dx + 4, top + 4), fill=(255, 220, 152, 172))
    # corner flourishes
    for sx, sy in ((0, 0), (256, 0), (0, 256), (256, 256)):
        for r in (13, 22, 32):
            d.arc((sx - r * 1.5, sy - r * 1.5, sx + r * 1.5, sy + r * 1.5), 0, 360, fill=gold, width=3)
    # vertical stems
    d.line((cx, cy + 58, cx, cy + 108), fill=light, width=3)
    d.ellipse((cx - 13, cy + 64, cx + 13, cy + 78), outline=gold, width=3)
    tile = tile.resize((512, 512), Image.Resampling.LANCZOS)
    pattern = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    for yy in range(0, size, 256):
        for xx in range(0, size, 256):
            pattern.alpha_composite(tile.resize((256, 256), Image.Resampling.LANCZOS), (xx, yy))
    out = base.convert("RGBA")
    out.alpha_composite(pattern)
    return out.convert("RGB")


if __name__ == "__main__":
    p = plaid()
    p.save(OUT / "jay_scarlet_tartan_swatch.png")
    b = brocade()
    b.save(OUT / "sunghoon_raspberry_brocade_swatch.png")
    print("wrote", OUT)
