"""Mod icon, restrained build: an aperture, a thin beam, a wafer outline.

Deliberately sparse — no grid, no tick ring, no flat cartoon cone. Everything is either a
one-pixel-precise stroke or a gradient, so it reads as instrument rather than illustration.
Strokes are built as masks and filled with a vertical gradient, because PIL cannot stroke
with a gradient directly.
"""
import math
from PIL import Image, ImageDraw, ImageFilter

S = 2048
k = S / 1024.0
CYAN = (52, 214, 232)
DIM = (26, 92, 110)
BG_TOP = (17, 24, 35)
BG_BOT = (9, 13, 20)


def P(x, y):
    return (x * k, y * k)


def vgrad(col_top, col_bot, h=256):
    g = Image.new("RGB", (1, h))
    gd = ImageDraw.Draw(g)
    for y in range(h):
        f = y / (h - 1)
        gd.point((0, y), fill=tuple(int(a + (b - a) * f) for a, b in zip(col_top, col_bot)))
    return g.resize((S, S), Image.BILINEAR)


# Full-bleed diagonal colour gradient: navy -> indigo -> teal, plus a soft cyan bloom behind
# the lens. The corners are part of the artwork now (no rounded alpha mask, no cut corners).
def diag_gradient(size, stops):
    small = 192
    g = Image.new("RGB", (small, small))
    px = g.load()
    for y in range(small):
        for x in range(small):
            t = (x + y) / (2.0 * (small - 1))
            for i in range(len(stops) - 1):
                t0, c0 = stops[i]
                t1, c1 = stops[i + 1]
                if t0 <= t <= t1:
                    f = (t - t0) / max(1e-6, t1 - t0)
                    px[x, y] = tuple(int(a + (b - a) * f) for a, b in zip(c0, c1))
                    break
            else:
                px[x, y] = stops[-1][1]
    return g.resize((size, size), Image.BICUBIC)


img = diag_gradient(S, [(0.0, (44, 34, 92)), (0.34, (24, 52, 118)),
                        (0.66, (12, 96, 128)), (1.0, (8, 140, 138))])

bloom = Image.new("RGBA", (S, S), (0, 0, 0, 0))
bd = ImageDraw.Draw(bloom)
bd.ellipse([P(512 - 300, 396 - 300), P(512 + 300, 396 + 300)], fill=(120, 226, 255, 74))
bd.ellipse([P(512 - 170, 396 - 170), P(512 + 170, 396 + 170)], fill=(120, 236, 255, 55))
img = Image.alpha_composite(img.convert("RGBA"), bloom.filter(ImageFilter.GaussianBlur(90 * k))).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")

# ------------------------------------------------------------------ lens
lx, ly, R = 512, 396, 178
ring = Image.new("L", (S, S), 0)
rd = ImageDraw.Draw(ring)
rd.ellipse([P(lx - R, ly - R), P(lx + R, ly + R)], outline=255, width=max(3, int(5 * k)))
ring_grad = vgrad((120, 244, 255), (18, 66, 82))
ring_rgba = ring_grad.convert("RGBA")
ring_rgba.putalpha(Image.composite(Image.new("L", (S, S), 235), Image.new("L", (S, S), 0), ring))
img = Image.alpha_composite(img.convert("RGBA"), ring_rgba).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")

# inner reference circle
d.ellipse([P(lx - R + 26, ly - R + 26), P(lx + R - 26, ly + R - 26)],
          outline=(110, 216, 232, 60), width=max(1, int(1.6 * k)))

# six aperture leaves: straight tangents to a 46 px opening, the way a real iris is bladed
R1, RI = R - 32, 46
off = math.acos(RI / R1)
for i in range(6):
    a = math.radians(60 * i - 90)
    p1 = (lx + math.cos(a) * R1, ly + math.sin(a) * R1)
    p2 = (lx + math.cos(a + off) * RI, ly + math.sin(a + off) * RI)
    d.line([P(*p1), P(*p2)], fill=(104, 220, 236, 165), width=max(2, int(2.6 * k)))
    # second, fainter leaf edge gives the blade thickness without filling it
    p3 = (lx + math.cos(a + 0.10) * R1, ly + math.sin(a + 0.10) * R1)
    p4 = (lx + math.cos(a + off + 0.10) * RI, ly + math.sin(a + off + 0.10) * RI)
    d.line([P(*p3), P(*p4)], fill=(104, 220, 236, 55), width=max(1, int(1.4 * k)))

# core
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([P(lx - 46, ly - 46), P(lx + 46, ly + 46)], fill=(120, 240, 255, 90))
glow = glow.filter(ImageFilter.GaussianBlur(26 * k))
img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")
d.ellipse([P(lx - 13, ly - 13), P(lx + 13, ly + 13)], fill=(214, 251, 255, 255))

# ------------------------------------------------------------------ beam: two thin edges + faint fill
wx, wy, wrx, wry = 512, 806, 216, 74
img = img.convert("RGB")
d = ImageDraw.Draw(img, "RGBA")
fill_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
fd = ImageDraw.Draw(fill_layer)
fd.polygon([P(lx - 44, ly + R - 6), P(lx + 44, ly + R - 6),
            P(wx + wrx - 46, wy - 6), P(wx - wrx + 46, wy - 6)], fill=(96, 220, 240, 40))
img = Image.alpha_composite(img.convert("RGBA"), fill_layer).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")
for sgn in (-1, 1):
    d.line([P(lx + sgn * 44, ly + R - 6), P(wx + sgn * (wrx - 46), wy - 6)],
           fill=(150, 240, 252, 165), width=max(2, int(2.4 * k)))

# ------------------------------------------------------------------ wafer: outline only
d.ellipse([P(wx - wrx + 6, wy - wry + 10), P(wx + wrx + 6, wy + wry + 10)], fill=(6, 12, 20, 90))
d.ellipse([P(wx - wrx, wy - wry), P(wx + wrx, wy + wry)], fill=(206, 232, 246, 26),
          outline=(196, 248, 255, 235), width=max(2, int(3 * k)))
d.ellipse([P(wx - wrx + 16, wy - wry + 13), P(wx + wrx - 16, wy + wry - 13)],
          outline=(186, 240, 252, 90), width=max(1, int(1.6 * k)))
# die streets: four hairlines, clipped to the disc
for gx in (-92, 0, 92):
    span = (wry - 14) * math.sqrt(max(0.0, 1 - (gx / (wrx - 18)) ** 2)) * 0.9
    d.line([P(wx + gx, wy - span), P(wx + gx, wy + span)], fill=(180, 240, 252, 80),
           width=max(1, int(1.4 * k)))
d.line([P(wx - 176, wy), P(wx + 176, wy)], fill=(180, 240, 252, 80), width=max(1, int(1.4 * k)))
# notch at the bottom of the disc
d.arc([P(wx - wrx, wy - wry), P(wx + wrx, wy + wry)], start=78, end=102,
      fill=(9, 13, 20, 255), width=max(3, int(5 * k)))
# rim light on the upper left
d.arc([P(wx - wrx, wy - wry), P(wx + wrx, wy + wry)], start=196, end=320,
      fill=(196, 248, 255, 190), width=max(2, int(3 * k)))

# ------------------------------------------------------------------ plate edge + ticks
d.rectangle([P(30, 30), P(994, 994)], outline=(190, 246, 255, 90), width=max(2, int(2.2 * k)))
arm, inset, lw = 64, 52, max(2, int(3.0 * k))
for cx, cy, sx, sy in ((inset, inset, 1, 1), (1024 - inset, inset, -1, 1),
                       (inset, 1024 - inset, 1, -1), (1024 - inset, 1024 - inset, -1, -1)):
    d.line([P(cx, cy), P(cx + sx * arm, cy)], fill=(214, 251, 255, 235), width=lw)
    d.line([P(cx, cy), P(cx, cy + sy * arm)], fill=(214, 251, 255, 235), width=lw)

out = img.convert("RGBA")
for size in (1024, 512, 400):
    out.resize((size, size), Image.LANCZOS).save("docs/logo_grad_%d.png" % size)
print("rendered docs/logo_precise_1024.png, 512, 400")
