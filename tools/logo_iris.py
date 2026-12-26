"""Mod icon: projection lens (iris) throwing light onto a wafer. No cube, no isometric block.

Brand plate (deep navy rounded square, cyan hairline, corner ticks) is kept; the subject is the
optical column. Two PIL rules this file respects:
  * draw on RGB, because translucent fills written straight onto RGBA overwrite alpha instead
    of blending;
  * accumulating strokes (the beam) go on their own layer and are composited once, or 160
    overlapping low-alpha lines build up into a solid slab.
"""
import math
from PIL import Image, ImageDraw, ImageFilter

S = 2048
BG = (13, 20, 29)
CYAN = (52, 214, 232)
CYAN_DIM = (30, 142, 162)
k = S / 1024.0


def P(x, y):
    return (x * k, y * k)


plate_box = [P(26, 26), P(998, 998)]
plate_mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(plate_mask).rounded_rectangle(plate_box, radius=148 * k, fill=255)

img = Image.new("RGB", (S, S), BG)
d = ImageDraw.Draw(img)
d.rounded_rectangle(plate_box, radius=148 * k, fill=BG)

# vertical gradient on the plate (a stack of translucent ellipses would just turn solid)
grad = Image.new("RGB", (1, 64))
gd = ImageDraw.Draw(grad)
for y in range(64):
    f = y / 63.0
    gd.point((0, y), fill=(int(21 + 7 * (1 - f)), int(30 + 9 * (1 - f)), int(44 + 11 * (1 - f))))
img.paste(grad.resize((S, S), Image.BILINEAR), (0, 0), plate_mask)
d = ImageDraw.Draw(img)
# engineering grid: 36 px cells, every fourth line brighter. Reads as a drafting sheet.
for gi in range(0, 1025, 36):
    a = 18 if (gi // 36) % 4 == 0 else 8
    d.line([P(gi, 26), P(gi, 998)], fill=(96, 176, 198, a), width=max(1, int(1.2 * k)))
    d.line([P(26, gi), P(998, gi)], fill=(96, 176, 198, a), width=max(1, int(1.2 * k)))
# vignette so the grid fades toward the rim
vig = Image.new("L", (S, S), 0)
ImageDraw.Draw(vig).ellipse([P(512 - 620, 512 - 620), P(512 + 620, 512 + 620)], fill=255)
vig = Image.eval(vig.filter(ImageFilter.GaussianBlur(120 * k)), lambda v: 255 - v)
shade = Image.new("RGBA", (S, S), (6, 10, 16, 195))
shade.putalpha(Image.composite(shade.split()[3], Image.new("L", (S, S), 0), vig))
img = Image.alpha_composite(img.convert("RGBA"), shade).convert("RGB")
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- light cone
# Three nested polygons instead of a per-row gradient: cheap, and the brightness falls off
# in three clean steps that survive the downsample to 32 px.
top_half, bot_half, y0, y1 = 112, 250, 452, 792
for shrink, alpha in ((0, 46), (42, 46), (92, 52)):
    th = max(14, top_half - shrink * 0.35)
    bh = bot_half - shrink
    d.polygon([P(512 - th, y0), P(512 + th, y0), P(512 + bh, y1), P(512 - bh, y1)],
              fill=(120, 232, 248, alpha))
for sgn in (-1, 1):
    d.line([P(512 + sgn * top_half, y0), P(512 + sgn * bot_half, y1)],
           fill=(196, 250, 255, 140), width=max(2, int(2.4 * k)))

# ---------------------------------------------------------------- focus scale + iris
lx, ly, r_out = 512, 386, 168
for i in range(72):
    a = math.radians(i * 5)
    long = i % 6 == 0
    r1 = r_out + 26
    r2 = r_out + (54 if long else 38)
    col = (120, 232, 246, 190 if long else 70)
    d.line([P(lx + math.cos(a) * r1, ly + math.sin(a) * r1),
            P(lx + math.cos(a) * r2, ly + math.sin(a) * r2)],
           fill=col, width=max(2, int((4 if long else 2) * k)))
d.ellipse([P(lx - r_out - 18, ly - r_out - 18), P(lx + r_out + 18, ly + r_out + 18)],
          fill=(15, 23, 33, 255))
d.ellipse([P(lx - r_out, ly - r_out), P(lx + r_out, ly + r_out)],
          fill=(17, 26, 37, 255), outline=CYAN + (255,), width=max(3, int(7 * k)))
d.ellipse([P(lx - r_out + 24, ly - r_out + 24), P(lx + r_out - 24, ly + r_out - 24)],
          outline=(126, 236, 250, 55), width=max(2, int(2.2 * k)))
hole, blades = 46, 6
for i in range(blades):
    a0 = math.radians(360.0 / blades * i + 5)
    a1 = math.radians(360.0 / blades * (i + 1) - 5)
    poly = [(lx + math.cos(a0) * (r_out - 26), ly + math.sin(a0) * (r_out - 26)),
            (lx + math.cos(a1) * (r_out - 26), ly + math.sin(a1) * (r_out - 26)),
            (lx + math.cos(a1 - 0.32) * hole, ly + math.sin(a1 - 0.32) * hole),
            (lx + math.cos(a0 + 0.32) * hole, ly + math.sin(a0 + 0.32) * hole)]
    d.polygon([P(*q) for q in poly], fill=(40, 54, 72, 255),
              outline=(146, 234, 248, 120), width=max(2, int(2.0 * k)))
hexr = 78
d.polygon([P(lx + math.cos(math.radians(60 * i - 90)) * hexr,
             ly + math.sin(math.radians(60 * i - 90)) * hexr) for i in range(6)],
          outline=(150, 238, 250, 120), width=max(2, int(2.4 * k)))
d.ellipse([P(lx - 36, ly - 36), P(lx + 36, ly + 36)], fill=CYAN + (120,))
d.ellipse([P(lx - 21, ly - 21), P(lx + 21, ly + 21)], fill=(206, 250, 255, 255))
d.arc([P(lx - r_out, ly - r_out), P(lx + r_out, ly + r_out)],
      start=198, end=328, fill=(196, 250, 255, 160), width=max(3, int(6 * k)))

# ---------------------------------------------------------------- wafer
wx, wy, rx, ry = 512, 842, 258, 94
d.ellipse([P(wx - rx, wy - ry + 16), P(wx + rx, wy + ry + 16)], fill=(7, 11, 17, 255))
d.ellipse([P(wx - rx, wy - ry), P(wx + rx, wy + ry)], fill=(22, 33, 46, 255),
          outline=(9, 14, 21, 255), width=max(3, int(6 * k)))
d.ellipse([P(wx - rx + 15, wy - ry + 12), P(wx + rx - 15, wy + ry - 12)], fill=(178, 194, 214, 255))
for gx in range(-rx + 62, rx - 20, 132):
    span = ry * math.sqrt(max(0.0, 1 - (gx / (rx - 16)) ** 2)) * 0.84
    d.line([P(wx + gx, wy - span), P(wx + gx, wy + span)],
           fill=(122, 148, 178, 58), width=max(1, int(1.6 * k)))
for gy in (0,):
    half = (rx - 20) * math.sqrt(max(0.0, 1 - (abs(gy) / (ry - 12)) ** 2))
    d.line([P(wx - half, wy + gy * 0.86), P(wx + half, wy + gy * 0.86)],
           fill=(122, 148, 178, 58), width=max(1, int(1.6 * k)))
# rim light only; a filled highlight ellipse just reads as a white blob on the disc
# silicon shading: two soft inner ellipses lift the disc without a gradient stack
for i, a in ((26, 22), (58, 16)):
    d.ellipse([P(wx - rx + 15 + i, wy - ry + 12 + i * 0.36), P(wx + rx - 15 - i, wy + ry - 12 - i * 0.36)],
              outline=(96, 120, 150, a), width=max(2, int(3 * k)))
d.arc([P(wx - rx + 15, wy - ry + 12), P(wx + rx - 15, wy + ry - 12)],
      start=190, end=350, fill=(120, 236, 250, 200), width=max(3, int(4.5 * k)))
d.polygon([P(wx - 32, wy + ry - 12), P(wx + 32, wy + ry - 12), P(wx + 20, wy + ry + 3),
           P(wx - 20, wy + ry + 3)], fill=(22, 33, 46, 255))

# ---------------------------------------------------------------- bloom
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gdr = ImageDraw.Draw(glow)
gdr.ellipse([P(lx - 96, ly - 96), P(lx + 96, ly + 96)], fill=(120, 240, 255, 130))
gdr.polygon([P(512 - 120, 452), P(512 + 120, 452), P(512 + 200, 700), P(512 - 200, 700)],
            fill=(120, 236, 250, 55))
glow = glow.filter(ImageFilter.GaussianBlur(46 * k))
img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- plate edge + ticks, last
d.rounded_rectangle(plate_box, radius=148 * k, outline=CYAN_DIM + (255,), width=max(2, int(3 * k)))
arm, inset, lw = 66, 82, max(3, int(4 * k))
for cx, cy, sx, sy in ((inset, inset, 1, 1), (1024 - inset, inset, -1, 1),
                       (inset, 1024 - inset, 1, -1), (1024 - inset, 1024 - inset, -1, -1)):
    d.line([P(cx, cy), P(cx + sx * arm, cy)], fill=CYAN + (255,), width=lw)
    d.line([P(cx, cy), P(cx, cy + sy * arm)], fill=CYAN + (255,), width=lw)
    # second, shorter arm turns each tick into a targeting bracket
    d.line([P(cx + sx * 16, cy + sy * 16), P(cx + sx * (arm - 30), cy + sy * 16)],
           fill=(120, 232, 246, 120), width=max(2, int(2.4 * k)))

out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
out.paste(img, (0, 0), plate_mask)
for size in (1024, 512, 400):
    out.resize((size, size), Image.LANCZOS).save("docs/logo_iris_%d.png" % size)
print("rendered docs/logo_iris_1024.png, 512, 400")
