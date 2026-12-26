"""Renders the AE2 Lithography mod icon: flat isometric cube, cyan optics, no gradients."""
from PIL import Image, ImageDraw, ImageFilter

S = 2048
BG = (13, 20, 29)
WHITE = (255, 255, 255)
LEFT = (228, 233, 240)
RIGHT = (188, 198, 210)
CYAN = (52, 214, 232)
CYAN_DIM = (30, 142, 162)

def p(pt, k):
    return (int(pt[0] * k), int(pt[1] * k))

img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
k = S / 1024.0

# background plate
d.rounded_rectangle([p((26, 26), k), p((998, 998), k)], radius=int(148 * k), fill=BG)
d.rounded_rectangle([p((26, 26), k), p((998, 998), k)], radius=int(148 * k),
                    outline=CYAN_DIM + (255,), width=max(2, int(3 * k)))

# corner ticks
arm, inset, lw = 66, 82, max(3, int(4 * k))
for cx, cy, sx, sy in ((inset, inset, 1, 1), (1024 - inset, inset, -1, 1),
                       (inset, 1024 - inset, 1, -1), (1024 - inset, 1024 - inset, -1, -1)):
    d.line([p((cx, cy), k), p((cx + sx * arm, cy), k)], fill=CYAN + (255,), width=lw)
    d.line([p((cx, cy), k), p((cx, cy + sy * arm), k)], fill=CYAN + (255,), width=lw)

# isometric cube
cx, cy = 512, 600
w_, h_, depth = 262, 150, 256
A = (cx, cy - 2 * h_)          # apex
B = (cx + w_, cy - h_)
C = (cx, cy)
D = (cx - w_, cy - h_)

top = [A, B, C, D]
left = [D, C, (cx, cy + depth), (cx - w_, cy - h_ + depth)]
right = [B, C, (cx, cy + depth), (cx + w_, cy - h_ + depth)]
for poly, fill in ((top, WHITE), (left, LEFT), (right, RIGHT)):
    d.polygon([p(q, k) for q in poly], fill=fill)

# observation window on the right face
def on_right(u, v):
    return (B[0] + u * (C[0] - B[0]), B[1] + u * (C[1] - B[1]) + v * depth)

win = [on_right(0.14, 0.24), on_right(0.88, 0.24), on_right(0.88, 0.72), on_right(0.14, 0.72)]
d.polygon([p(q, k) for q in win], fill=(22, 34, 46))
inner = [on_right(0.19, 0.29), on_right(0.83, 0.29), on_right(0.83, 0.67), on_right(0.19, 0.67)]
d.polygon([p(q, k) for q in inner], fill=CYAN)
for uu in (0.51,):
    d.line([p(on_right(uu, 0.29), k), p(on_right(uu, 0.67), k)], fill=(18, 28, 38), width=max(2, int(5 * k)))

# aperture ring on the top face: reads as the projection lens
ring_cy = cy - 2 * h_ + 96
d.ellipse([p((cx - 92, ring_cy - 46), k), p((cx + 92, ring_cy + 46), k)],
          outline=CYAN + (255,), width=max(4, int(9 * k)))
d.ellipse([p((cx - 34, ring_cy - 17), k), p((cx + 34, ring_cy + 17), k)], fill=CYAN)

# two hairlines inside the ring, mask style
d.line([p((cx - 62, ring_cy), k), p((cx - 40, ring_cy), k)], fill=CYAN_DIM + (255,), width=max(2, int(5 * k)))
d.line([p((cx + 40, ring_cy), k), p((cx + 62, ring_cy), k)], fill=CYAN_DIM + (255,), width=max(2, int(5 * k)))

# glow around the lens ring
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([p((cx - 92, ring_cy - 46), k), p((cx + 92, ring_cy + 46), k)], fill=CYAN + (255,))
gd.polygon([p(q, k) for q in win], fill=CYAN + (255,))
img = Image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(int(26 * k))), img)

out = img.resize((512, 512), Image.LANCZOS)
out.save("docs/logo_new_512.png")
out.resize((400, 400), Image.LANCZOS).save("docs/logo_new_400.png")
out.resize((1024, 1024), Image.NEAREST).save("docs/logo_new_1024.png")
print("ok")
