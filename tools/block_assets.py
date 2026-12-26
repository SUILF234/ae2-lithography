#!/usr/bin/env python3
"""Advanced block textures, models and blockstates for AE2 Lithography.

Textures are recoloured from the Applied Energistics 2 texture sheet (the same
16x16 pixel language), then upscaled to 32x32 and finished with modern panel
details so the multiblock machinery looks crisp next to AE2 blocks.
"""
from __future__ import annotations

import colorsys
import copy
import io
import json
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
AE2_JAR = ROOT / '.research' / 'ae2.jar'

# ---------------------------------------------------------------------------
# palettes
# ---------------------------------------------------------------------------

PALETTES = {
    'white': dict(dark=(203, 208, 214), mid=(246, 247, 249), light=(255, 255, 255), glow=(214, 240, 255)),
    'glass': dict(dark=(198, 220, 228), mid=(226, 240, 246), light=(255, 255, 255), glow=(190, 240, 255)),
    'steel': dict(dark=(22, 27, 35), mid=(58, 72, 88), light=(146, 168, 190), glow=(86, 214, 255)),
    'casing': dict(dark=(19, 24, 32), mid=(48, 62, 78), light=(127, 152, 176), glow=(79, 198, 255)),
    'clean': dict(dark=(118, 132, 148), mid=(176, 190, 204), light=(226, 236, 245), glow=(140, 226, 255)),
    'optic': dict(dark=(13, 20, 28), mid=(40, 58, 76), light=(130, 200, 226), glow=(176, 240, 255)),
    'duv': dict(dark=(21, 17, 43), mid=(56, 46, 96), light=(156, 140, 226), glow=(186, 150, 255)),
    'euv': dict(dark=(24, 19, 40), mid=(58, 50, 96), light=(206, 198, 248), glow=(226, 190, 255)),
    'intake': dict(dark=(16, 30, 32), mid=(40, 76, 78), light=(120, 200, 190), glow=(86, 246, 208)),
    'outlet': dict(dark=(32, 24, 14), mid=(84, 62, 30), light=(206, 168, 96), glow=(255, 186, 100)),
    'energy': dict(dark=(40, 24, 12), mid=(104, 64, 24), light=(236, 178, 82), glow=(255, 214, 120)),
}

FACES = ('north', 'south', 'east', 'west', 'up', 'down')


def ensure_palette(key, hex_color):
    """Registers an ad-hoc palette for a station accent colour."""
    if key in PALETTES:
        return key
    h = hex_color.lstrip('#')
    base = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    PALETTES[key] = dict(
        dark=tuple(int(c * 0.44) for c in base),
        mid=base,
        light=tuple(int(c + (255 - c) * 0.45) for c in base),
        glow=tuple(int(c + (255 - c) * 0.62) for c in base))
    return key


def shade(c, f):
    if f >= 0:
        return tuple(int(x + (255 - x) * f) for x in c)
    return tuple(int(x * (1 + f)) for x in c)


def opaque(size=(32, 32), color=(0, 0, 0)):
    """RGB canvas: ImageDraw only blends alpha when the target is RGB.

    Drawing translucent detail straight onto an RGBA texture stored the *unblended*
    fill colour with alpha 12-170, so machine faces ended up see-through. All opaque
    textures are therefore painted in RGB and converted once at the end.
    """
    return Image.new('RGB', size, color)


def overlay(base, painter):
    """Runs painter() on a transparent layer and blends it over base (keeps real alpha)."""
    layer = Image.new('RGBA', base.size, (0, 0, 0, 0))
    painter(ImageDraw.Draw(layer, 'RGBA'))
    return Image.alpha_composite(base, layer)


# ---------------------------------------------------------------------------
# texture pipeline
# ---------------------------------------------------------------------------

def ae2_texture(name, crop=None):
    with zipfile.ZipFile(AE2_JAR) as jar:
        raw = jar.read(f'assets/ae2/textures/block/{name}')
    img = Image.open(io.BytesIO(raw)).convert('RGBA')
    if crop:
        img = img.crop(crop)
    if img.size != (16, 16):
        img = img.resize((16, 16), Image.NEAREST)
    return img


def recolor(img, pal, glow_strength=1.0):
    out = Image.new('RGBA', img.size, (0, 0, 0, 0))
    src = img.load()
    dst = out.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, a = src[x, y]
            if a == 0:
                continue
            _, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            if lum < 0.5:
                t = lum / 0.5
                c = [pal['dark'][i] + (pal['mid'][i] - pal['dark'][i]) * t for i in range(3)]
            else:
                t = (lum - 0.5) / 0.5
                c = [pal['mid'][i] + (pal['light'][i] - pal['mid'][i]) * t for i in range(3)]
            if s > 0.30 and v > 0.40:
                k = min(1.0, (s - 0.30) / 0.40) * min(1.0, v / 0.75) * glow_strength
                c = [c[i] * (1 - k) + pal['glow'][i] * k for i in range(3)]
            dst[x, y] = (int(max(0, min(255, c[0]))), int(max(0, min(255, c[1]))),
                         int(max(0, min(255, c[2]))), a)
    return out


def panel_detail(img, pal, bolts=True):
    """Adds the modern, minimal hardware look: fine inner border + corner bolts."""
    edge = shade(pal['dark'], -0.35)
    hi = shade(pal['light'], 0.25)

    def paint(d):
        d.rectangle([1, 1, 30, 30], outline=edge + (170,))
        d.line([2, 2, 29, 2], fill=hi + (70,))
        if bolts:
            for cx, cy in ((3, 3), (27, 3), (3, 27), (27, 27)):
                d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=edge + (220,))
                d.point((cx, cy), fill=hi + (230,))

    return overlay(img, paint)


def tech_texture(name, pal_key, crop=None, glow=1.0, detail=True, bolts=True):
    pal = PALETTES[pal_key]
    img = recolor(ae2_texture(name, crop), pal, glow)
    img = img.resize((32, 32), Image.NEAREST)
    if detail:
        panel_detail(img, pal, bolts)
    return img


def flat_panel(pal_key, base='mid', light=0.06, dark=-0.10, inset=False, edge=True,
               seam=True, lid=False):
    """Machined panel: soft gradient, crisp bevel, one recessed seam so the tile reads at icon size."""
    pal = PALETTES[pal_key]
    img = opaque()
    top = shade(pal[base], light)
    bot = shade(pal[base], dark)
    d = ImageDraw.Draw(img)
    for y in range(32):
        t = y / 31.0
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (31, y)], fill=c + (255,))
    if edge:
        # outer bevel: lit top/left, shaded bottom/right, no heavy full outline
        d.line([(0, 0), (31, 0)], fill=shade(pal['light'], 0.16) + (150,))
        d.line([(0, 0), (0, 31)], fill=shade(pal['light'], 0.10) + (120,))
        d.line([(0, 31), (31, 31)], fill=shade(pal['dark'], -0.38) + (170,))
        d.line([(30, 2), (30, 30)], fill=shade(pal['dark'], -0.30) + (120,))
    if seam:
        d.rectangle([3, 3, 28, 28], outline=shade(pal['dark'], -0.22) + (78,))
        d.line([(4, 4), (27, 4)], fill=shade(pal['light'], 0.10) + (70,))
    # corner fasteners on machined panels
    for cx, cy in ((4, 4), (27, 4), (4, 27), (27, 27)):
        d.rectangle([cx, cy, cx + 1, cy + 1], fill=shade(pal['dark'], -0.30) + (150,))
        d.point((cx, cy), fill=shade(pal['light'], 0.2) + (180,))
    if lid:
        d.rectangle([6, 6, 25, 25], outline=shade(pal['dark'], -0.18) + (60,))
    if inset:
        d.rectangle([2, 2, 29, 29], outline=shade(pal['dark'], -0.28) + (110,))
        d.line([(2, 2), (29, 2)], fill=shade(pal['dark'], -0.42) + (90,))
    return img.convert('RGBA')


def machine_side(pal_key, accent_key):
    """Cabinet wall: white plate, service seam, recessed vent bank, one accent hairline."""
    pal = PALETTES[pal_key]
    acc = PALETTES[accent_key]
    img = pure_panel(251).convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    # service seam across the lower third
    d.line([(3, 20), (28, 20)], fill=shade(pal['dark'], -0.30) + (120,))
    d.line([(3, 21), (28, 21)], fill=shade(pal['light'], 0.12) + (90,))
    # recessed vent bank: framed, three louvres with top highlight
    d.rectangle([17, 7, 28, 19], outline=shade(pal['dark'], -0.22) + (90,))
    for y in (9, 13, 17):
        d.rectangle([18, y, 27, y + 1], fill=shade(pal['dark'], -0.55) + (165,))
        d.line([(18, y + 2), (27, y + 2)], fill=shade(pal['light'], 0.10) + (60,))
    # cabinet fasteners beside the vent bank
    _rivet(d, 5, 9)
    _rivet(d, 5, 16)
    # accent hairline near the bottom
    d.line([(4, 25), (27, 25)], fill=acc['glow'] + (165,))
    for cx, cy, sx, sy in ((3, 3, 1, 1), (28, 28, -1, -1)):
        d.line([(cx, cy), (cx + sx * 5, cy)], fill=ICON_CYAN_DIM + (200,))
        d.line([(cx, cy), (cx, cy + sy * 5)], fill=ICON_CYAN_DIM + (200,))
        d.point((cx, cy), fill=ICON_CYAN + (240,))
    return img.convert('RGBA')


def machine_top(pal_key, accent_key):
    """Cabinet lid: bright plate, lid seam, and a concentric projection-lens ring."""
    pal = PALETTES[pal_key]
    acc = PALETTES[accent_key]
    img = pure_panel(255, plate=True).convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    # lid seam inset 6px
    d.rectangle([6, 6, 25, 25], outline=shade(pal['dark'], -0.18) + (60,))
    # concentric lens: outer bezel, accent ring, dark lens with a lit glint
    d.ellipse([7, 9, 24, 23], outline=shade(pal['dark'], -0.25) + (220,), width=2)
    d.ellipse([10, 12, 21, 20], outline=acc['glow'] + (230,), width=2)
    d.ellipse([13, 14, 18, 18], fill=shade(pal['dark'], -0.35) + (255,))
    d.point((15, 15), fill=acc['glow'] + (240,))
    d.line([(3, 16), (5, 16)], fill=ICON_CYAN_DIM + (190,))
    d.line([(26, 16), (28, 16)], fill=ICON_CYAN_DIM + (190,))
    d.line([(6, 6), (25, 6)], fill=acc['glow'] + (70,))
    return img.convert('RGBA')


def flat_glow(pal_key):
    pal = PALETTES[pal_key]
    img = opaque(color=pal['glow'])
    d = ImageDraw.Draw(img, 'RGBA')
    d.line([(0, 14), (31, 14)], fill=shade(pal['glow'], 0.35) + (120,))
    d.line([(0, 17), (31, 17)], fill=shade(pal['glow'], -0.3) + (90,))
    return img.convert('RGBA')


def flat_glass(pal_key):
    """Optical barrel wall: navy body with cyan glints, matches the icon's dark plate."""
    img = opaque()
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(32):
        t = y / 31.0
        c = (int(18 + 18 * t), int(29 + 30 * t), int(41 + 40 * t))
        d.line([(0, y), (31, y)], fill=c + (255,))
    d.line([(0, 4), (31, 4)], fill=ICON_CYAN + (160,))
    d.line([(0, 5), (31, 5)], fill=ICON_CYAN + (60,))
    d.line([(0, 27), (31, 27)], fill=ICON_CYAN_DIM + (150,))
    d.line([(0, 0), (31, 0)], fill=(9, 14, 21, 230))
    d.line([(0, 31), (31, 31)], fill=(9, 14, 21, 230))
    for x in (5, 16, 27):
        d.line([(x, 0), (x, 31)], fill=(255, 255, 255, 18))
    return img.convert('RGBA')


def flat_cavity():
    img = opaque(color=(9, 12, 16))
    d = ImageDraw.Draw(img, 'RGBA')
    d.line([(0, 0), (31, 0)], fill=(0, 0, 0, 120))
    return img.convert('RGBA')


def flat_face(pal_key):
    """Port socket: recessed well, accent locating ring, one connector slot."""
    pal = PALETTES[pal_key]
    img = pure_panel(250).convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    # outer bezel, recessed well
    d.rectangle([5, 5, 26, 26], fill=shade(pal['dark'], -0.08) + (255,))
    d.rectangle([7, 7, 24, 24], fill=shade(pal['dark'], -0.45) + (255,))
    # accent locating ring
    d.rectangle([10, 10, 21, 21], outline=pal['glow'] + (180,))
    # connector slot
    d.rectangle([12, 14, 19, 17], fill=pal['glow'] + (220,))
    d.rectangle([13, 15, 18, 16], fill=shade(pal['dark'], -0.2) + (255,))
    # bezel screws
    for cx, cy in ((7, 7), (24, 7), (7, 24), (24, 24)):
        _rivet(d, cx, cy, tone=120, alpha=200)
    return img.convert('RGBA')


ICON_CYAN = (52, 214, 232)
ICON_CYAN_DIM = (34, 150, 168)
ICON_NAVY = (13, 20, 29)


def _rivet(d, x, y, tone=176, alpha=210):
    """One machined fastener: 2x2 dark head with a single lit pixel, on a 32px tile."""
    d.rectangle([x, y, x + 1, y + 1], fill=(tone, tone + 6, tone + 12, alpha))
    d.point((x, y), fill=(236, 240, 245, min(235, alpha + 20)))


def pure_panel(value=252, plate=False, edge=30):
    """Hull plate: matte white slab with a soft bevel, inset seam, corner rivets.

    The wall stays one continuous surface: no hard full outline per tile (that
    turned a wall of casings into a grid of picture frames). Depth comes from a
    faint brushed sheen, a recessed seam line and four small corner fasteners.
    """
    top = min(255, value + 3)
    mid = value
    bot = max(218, value - 16)
    img = opaque(color=(mid, mid, min(255, mid + 3)))
    d = ImageDraw.Draw(img, 'RGBA')
    # vertical gradient: bright top, calm bottom
    for y in range(32):
        t = y / 31.0
        c = top + (bot - top) * t
        d.line([(0, y), (31, y)], fill=(int(c), int(c), min(255, int(c) + 3), 255))
    # faint brushed horizontal sheen
    for y in (7, 15, 23):
        d.line([(0, y), (31, y)], fill=(255, 255, 255, 10))
        d.line([(0, y + 1), (31, y + 1)], fill=(190, 198, 208, 8))
    # soft continuous bevel: lit top/left, shaded bottom/right, no rectangle outline
    d.line([(0, 0), (31, 0)], fill=(255, 255, 255, 110))
    d.line([(0, 0), (0, 31)], fill=(255, 255, 255, 80))
    d.line([(0, 31), (31, 31)], fill=(176, 184, 194, 80))
    d.line([(31, 0), (31, 31)], fill=(176, 184, 194, 55))
    # recessed seam, inset 4px
    seam = (188, 196, 206, max(34, min(edge, 58)))
    d.rectangle([4, 4, 27, 27], outline=seam)
    d.line([(5, 5), (26, 5)], fill=(255, 255, 255, 70))
    d.line([(5, 5), (5, 26)], fill=(255, 255, 255, 50))
    # corner rivets
    for cx, cy in ((3, 3), (28, 3), (3, 28), (28, 28)):
        _rivet(d, cx, cy)
    # quiet technical ticks: two opposite corners on plain plates, four on lid plates
    if plate:
        corners = ((2, 2, 1, 1), (29, 2, -1, 1), (2, 29, 1, -1), (29, 29, -1, -1))
    else:
        corners = ((2, 2, 1, 1), (29, 29, -1, -1))
    for cx, cy, sx, sy in corners:
        d.line([(cx, cy), (cx + sx * 5, cy)], fill=ICON_CYAN_DIM + (120,))
        d.line([(cx, cy), (cx, cy + sy * 5)], fill=ICON_CYAN_DIM + (120,))
        d.point((cx, cy), fill=ICON_CYAN + (150,))
    return img.convert('RGBA')


def flat_viewport(pal_key='glass', alpha=38):
    """Observation window: only the outer frame rails are drawn; the pane is pure transparent."""
    img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))

    def frame(d):
        d.rectangle([0, 0, 31, 2], fill=ICON_NAVY + (255,))
        d.rectangle([0, 29, 31, 31], fill=ICON_NAVY + (255,))
        d.rectangle([0, 0, 2, 31], fill=ICON_NAVY + (255,))
        d.rectangle([29, 0, 31, 31], fill=ICON_NAVY + (255,))
        # frame fasteners
        for cx, cy in ((3, 3), (28, 3), (3, 28), (28, 28)):
            d.point((cx, cy), fill=(150, 190, 205, 220))

    return overlay(img, frame)


def dark_variant(img, pal_key):
    """Unformed / idle variant: same silhouette, much darker plating."""
    out = img.copy()
    px = out.load()
    for y in range(out.size[1]):
        for x in range(out.size[0]):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            px[x, y] = (int(r * 0.42), int(g * 0.45), int(b * 0.52), a)
    return out


# ---------------------------------------------------------------------------
# model helpers
# ---------------------------------------------------------------------------

def F(all_tex=None, **kw):
    faces = {}
    if all_tex:
        faces = {f: all_tex for f in FACES}
    faces.update(kw)
    return faces


def E(x0, y0, z0, x1, y1, z1, face_map, rot=None):
    element = {
        'from': [x0, y0, z0],
        'to': [x1, y1, z1],
        'faces': {k: {'texture': v} for k, v in face_map.items()},
    }
    if rot:
        element['rotation'] = rot
    return element


_EPS = 0.04
_DIR_AXIS = {'north': (2, -1), 'south': (2, 1), 'west': (0, -1), 'east': (0, 1), 'down': (1, -1), 'up': (1, 1)}
_DIR_SPAN = {'north': (0, 1), 'south': (0, 1), 'west': (1, 2), 'east': (1, 2), 'down': (0, 2), 'up': (0, 2)}


def _element_faces(el):
    out = []
    for d, (ax, sign) in _DIR_AXIS.items():
        if d not in el['faces']:
            continue
        plane = el['to'][ax] if sign > 0 else el['from'][ax]
        a, b = _DIR_SPAN[d]
        out.append((d, round(plane, 4), (el['from'][a], el['to'][a], el['from'][b], el['to'][b])))
    return out


def _overlaps(r, r2):
    return (min(r[1], r2[1]) - max(r[0], r2[0]) > 1e-3
            and min(r[3], r2[3]) - max(r[2], r2[2]) > 1e-3)


def resolve_coplanar(elements):
    """Nudge nested detail plates outward until no two faces share one plane.

    Every face of a block model is drawn unconditionally, so a detail plate that
    sits exactly on the housing plane (the old port/CPU fronts all started at
    z = 0) produces two coplanar quads with different textures: the driver picks
    a different winner per pixel and the face shimmers.  Details are listed after
    the body, so shifting the later element outward by 0.04 of a block removes
    the coincidence while staying invisible at 16 px.
    """
    for _ in range(24):
        faces = [(i, d, plane, r) for i, el in enumerate(elements) for (d, plane, r) in _element_faces(el)]
        hit = False
        for i, d, plane, r in faces:
            for j, d2, plane2, r2 in faces:
                if j <= i or d2 != d or abs(plane2 - plane) > 1e-3 or not _overlaps(r, r2):
                    continue
                # keep the housing where it is, lift the later detail plate off its plane
                ax, sign = _DIR_AXIS[d]
                elements[j]['from'][ax] += sign * _EPS
                elements[j]['to'][ax] += sign * _EPS
                hit = True
                break
            if hit:
                break
        if not hit:
            return elements
    return elements


def apply_cullface(elements):
    """Let the game drop faces that sit on a block boundary and face a solid neighbour."""
    for el in elements:
        for d, (ax, sign) in _DIR_AXIS.items():
            face = el['faces'].get(d)
            if not face:
                continue
            plane = el['to'][ax] if sign > 0 else el['from'][ax]
            if abs(plane) < 1e-6 or abs(plane - 16) < 1e-6:
                face['cullface'] = d
    return elements


def model(textures, elements, render_type=None, ambient_occlusion=True):
    # parent block/block supplies the display transforms; without it the item form
    # is rendered straight-on and only the north face is visible.
    textures = dict(textures)
    if 'particle' not in textures:
        # every block needs a particle sprite, otherwise breaking it throws the
        # black/magenta missing-texture squares onto the screen
        textures['particle'] = textures.get('side') or next(iter(textures.values()))
    body = copy.deepcopy(elements)
    resolve_coplanar(body)
    apply_cullface(body)
    data = {'parent': 'block/block', 'textures': textures, 'elements': body}
    if render_type:
        data['render_type'] = render_type
    if not ambient_occlusion:
        data['ambientocclusion'] = False
    return data


# ---------------------------------------------------------------------------
# per-block geometry
# ---------------------------------------------------------------------------

def geom_cpu(t):
    """Crafting CPU unit: solid body, recessed face plate, glow bar and two bays."""
    return [
        E(0, 0, 0, 16, 16, 16, F('#side', up='#top', down='#bottom')),
        E(1.4, 1.4, 0, 14.6, 14.6, 0.9, F('#plate', up='#side', down='#side', east='#side', west='#side')),
        E(3.0, 10.6, 0, 13.0, 13.4, 1.15, F('#glow', up='#side', down='#side', east='#side', west='#side')),
        E(3.0, 6.8, 0, 13.0, 9.6, 1.15, F('#cavity', up='#side', down='#side', east='#side', west='#side')),
        E(3.0, 3.0, 0, 13.0, 5.8, 1.15, F('#cavity', up='#side', down='#side', east='#side', west='#side')),
        E(0, 15.4, 0.6, 16, 16, 15.4, F('#plate', up='#top', down='#side')),
    ]


def geom_controller(t):
    """Cabinet: solid body, protruding front panel, glowing screen and vent slots."""
    return [
        E(0, 0, 0, 16, 16, 16, F('#side', up='#top', down='#bottom')),
        E(1.2, 1.6, 0, 14.8, 13.4, 0.9, F('#front', up='#side', down='#side', east='#side', west='#side')),
        E(2.6, 7.6, 0, 13.4, 12.2, 1.35, F('#glow', up='#side', down='#side', east='#side', west='#side')),
        E(3.4, 8.2, 0, 12.6, 11.6, 1.45, F('#cavity', north='#display')),
        E(2.6, 3.0, 0, 6.6, 6.4, 1.2, F('#cavity', north='#display',
                                         up='#side', down='#side', east='#side', west='#side')),
        E(9.4, 3.0, 0, 13.4, 6.4, 1.2, F('#cavity', north='#display',
                                         up='#side', down='#side', east='#side', west='#side')),
        E(2.6, 6.7, 0, 13.4, 7.3, 1.1, F('#glow')),
        E(0, 13.8, 0.8, 16, 15.2, 15.2, F('#plate', up='#top', down='#side')),
    ]


def flat_vent():
    """Grey louvre strip for cabinet vents; dark but never a black hole."""
    img = opaque(color=(70, 79, 92))
    d = ImageDraw.Draw(img, 'RGBA')
    d.line([(0, 0), (31, 0)], fill=(196, 202, 212, 255))
    d.line([(0, 31), (31, 31)], fill=(44, 50, 60, 255))
    for y in range(4, 30, 6):
        d.line([(2, y), (29, y)], fill=(34, 39, 48, 220))
        d.line([(2, y + 1), (29, y + 1)], fill=(96, 105, 118, 180))
    return img.convert('RGBA')


def controller_display(pal_key, accent_key):
    """Recessed read-out for the controller face: navy glass with cyan scan lines."""
    acc = PALETTES[accent_key]
    img = opaque(color=(15, 23, 33))
    d = ImageDraw.Draw(img, 'RGBA')
    # faint scan-lines
    for y in (7, 11, 15, 19, 23):
        d.line([(4, y), (27, y)], fill=acc['glow'] + (46,))
    # read-out rows, header bar on top
    d.rectangle([4, 5, 27, 6], fill=acc['glow'] + (205,))
    for y, w in ((9, 19), (13, 23), (17, 17), (21, 21)):
        d.rectangle([4, y, 4 + w, y + 1], fill=acc['glow'] + (165,))
    # bezel edge and a soft top glint
    d.rectangle([0, 0, 31, 31], outline=(9, 14, 21, 255))
    d.line([(1, 1), (30, 1)], fill=(96, 224, 242, 60))
    d.line([(1, 1), (1, 30)], fill=(96, 224, 242, 40))
    return img.convert('RGBA')


def station_screen(pal_key, accent_key, lit=False):
    """Front face of a process bench: recessed display on a white cabinet."""
    pal = PALETTES[pal_key]
    acc = PALETTES[accent_key]
    img = pure_panel(250).convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    # bezel: light frame around the recessed dark screen
    d.rectangle([4, 4, 27, 27], fill=shade(pal['dark'], -0.05) + (255,))
    d.rectangle([5, 5, 26, 26], fill=(18, 22, 28, 255) if not lit else shade(acc['mid'], -0.2) + (255,))
    # bezel corner screws
    for cx, cy in ((6, 6), (25, 6), (6, 25), (25, 25)):
        _rivet(d, cx, cy, tone=120, alpha=200)
    if lit:
        # live read-out: header bar, stacked accent lines, sweeping trace
        d.rectangle([8, 7, 23, 8], fill=acc['glow'] + (200,))
        for i, y in enumerate((11, 15, 19)):
            width = 16 - i * 3
            d.rectangle([8, y, 8 + width, y + 1], fill=shade(acc['glow'], 0.15 if i % 2 else -0.15) + (230,))
        d.line([(8, 23), (13, 21), (18, 22), (23, 18)], fill=acc['glow'] + (255,))
        d.rectangle([24, 7, 25, 8], fill=acc['glow'] + (255,))
    else:
        d.line([(8, 22), (13, 19), (18, 21), (23, 17)], fill=shade(acc['dark'], 0.1) + (150,))
        for y in (11, 15, 19):
            d.line([(8, y), (23, y)], fill=shade(acc['dark'], 0.05) + (120,))
        d.rectangle([24, 7, 25, 8], fill=shade(acc['dark'], 0.1) + (255,))
    # accent strip under the screen
    d.line([(6, 29), (25, 29)], fill=acc['glow'] + (150,))
    return img.convert('RGBA')


def geom_station(t):
    """1x1x1 process bench: white cabinet, recessed screen, vents and a foot band."""
    return [
        E(0, 0, 0, 16, 16, 16, F('#side', up='#top', down='#bottom')),
        E(1.4, 1.4, 0, 14.6, 14.6, 0.9, F('#plate', up='#side', down='#side',
                                          east='#side', west='#side')),
        E(2.6, 2.6, 0, 13.4, 13.4, 0.9, F('#front', up='#plate', down='#plate',
                                          east='#plate', west='#plate')),
        E(0.6, 15.0, 0, 15.4, 15.6, 0.7, F('#vent')),
        E(0.6, 0.5, 0, 15.4, 1.0, 0.7, F('#vent')),
    ]


def geom_shell(t):
    """Casing: one plain full cube, so the hull has no cut corner and joins seamlessly."""
    return [
        E(0, 0, 0, 16, 16, 16, F('#side', up='#top', down='#bottom')),
    ]


def geom_frame(t):
    """Granite base: dark plinth with a lighter machined cap."""
    return [
        E(0, 0, 0, 16, 14.2, 16, F('#side', up='#top', down='#bottom')),
        E(0, 14.2, 0, 16, 16, 16, F('#plate', up='#top', down='#side')),
    ]


def geom_optical_table(t):
    """Optical bench: thick slab with an inset ground plate."""
    return [
        E(0, 0, 0, 16, 12.6, 16, F('#side', up='#top', down='#bottom')),
        E(0.6, 12.6, 0.6, 15.4, 16, 15.4, F('#plate', up='#top', down='#side')),
    ]


def geom_window(t):
    """Single transparent pane on the front face only; the top is a plain frame frame.

    No full glass cube: side/back faces are not modelled, so the block reads as
    a thin window set into the wall rather than a solid glass block.
    """
    return [
        # front pane: one thin plane facing south, frame texture only
        E(0, 0, 15.85, 16, 16, 16, {'south': '#glass'}),
        # plain frame lid across the top, ordinary machine panel on the up face
        E(0, 15.2, 0, 16, 16, 16, F('#plate', up='#top', down='#side')),
    ]


def geom_port(t, kind='load'):
    """Interface hatch: solid housing, recessed socket and one connector."""
    return [
        E(0, 0, 0, 16, 16, 16, F('#side', up='#top', down='#bottom')),
        E(1.8, 1.8, 0, 14.2, 14.2, 1.0, F('#plate', up='#side', down='#side', east='#side', west='#side')),
        E(3.6, 3.6, 0, 12.4, 12.4, 1.4, F('#face', up='#side', down='#side', east='#side', west='#side')),
        E(5.2, 6.6, 0, 10.8, 9.4, 1.6, F('#glow')),
        E(6.0, 4.4, 0, 10.0, 6.2, 1.6, F('#cavity')),
        E(6.0, 9.8, 0, 10.0, 11.6, 1.6, F('#cavity')),
    ]


def _mount(t):
    """Deck plinth plus two risers: optical parts stand on the roof deck."""
    return [
        E(0, 0, 1.0, 16, 2.6, 15.0, F('#side', up='#top', down='#bottom')),
        E(0.8, 2.6, 4.0, 3.4, 6.0, 12.0, F('#plate')),
        E(12.6, 2.6, 4.0, 15.2, 6.0, 12.0, F('#plate')),
    ]


def _module(t, rings=2, lens=True, box_top=False, band=False):
    """Optical barrel along +X: deck, risers, tube, flanges, rings, end lens."""
    els = _mount(t) + [
        E(1.4, 5.4, 4.0, 14.6, 14.8, 12.0, F('#side', up='#top', down='#bottom')),
        E(0.6, 4.6, 3.2, 2.2, 15.6, 12.8, F('#plate')),
        E(13.8, 4.6, 3.2, 15.4, 15.6, 12.8, F('#plate')),
    ]
    xs = [5.2, 8.6] if rings == 2 else [4.6, 7.4, 10.2]
    for x in xs[:rings]:
        els.append(E(x, 5.0, 3.6, x + 0.9, 15.2, 12.4, F('#plate')))
    if band:
        els.append(E(2.6, 8.4, 3.8, 13.4, 9.3, 4.3, F('#glow')))
        els.append(E(2.6, 8.4, 11.7, 13.4, 9.3, 12.2, F('#glow')))
    if box_top:
        els.append(E(4.2, 14.8, 5.2, 9.8, 16, 10.8, F('#plate', up='#top')))
        els.append(E(5.0, 13.6, 5.6, 9.0, 14.8, 10.4, F('#glow')))
    if lens:
        els.append(E(15.4, 6.2, 5.6, 16, 13.6, 10.4, F('#lens')))
    return els


def geom_lamp(t):
    return _module(t, rings=2, band=True)


def geom_iline_projection(t):
    return _module(t, rings=3)


def geom_excimer(t):
    return _module(t, rings=2, box_top=True)


def geom_duv_projection(t):
    return _module(t, rings=3)


def geom_euv_projection(t):
    return _module(t, rings=3)


def geom_reticle_stage(t):
    """Reticle stage: deck, rail bed, travelling carriage and the reticle holder."""
    return _mount(t) + [
        E(1.0, 5.4, 3.0, 15.0, 6.6, 13.0, F('#plate', up='#top')),
        E(1.6, 6.6, 3.8, 3.4, 7.0, 12.2, F('#plate')),
        E(12.6, 6.6, 3.8, 14.4, 7.0, 12.2, F('#plate')),
        E(4.4, 6.6, 4.6, 11.6, 7.8, 11.4, F('#plate', up='#top')),
        E(4.4, 7.8, 4.6, 5.4, 12.4, 11.4, F('#plate')),
        E(10.6, 7.8, 4.6, 11.6, 12.4, 11.4, F('#plate')),
        E(4.4, 11.8, 4.6, 11.6, 12.4, 6.4, F('#plate')),
        E(5.4, 7.8, 5.6, 10.6, 11.8, 10.4, F('#lens')),
    ]


def geom_wafer_stage(t):
    """Wafer stage: deck, rail bed, chuck disc and a glowing vacuum ring."""
    return _mount(t) + [
        E(1.0, 5.4, 3.0, 15.0, 6.6, 13.0, F('#plate', up='#top')),
        E(4.0, 6.6, 4.0, 12.0, 9.2, 12.0, F('#plate', up='#top')),
        E(4.8, 9.2, 4.8, 11.2, 11.4, 11.2, F('#side', up='#top')),
        E(5.6, 11.4, 5.6, 10.4, 12.0, 10.4, F('#glow', up='#lens')),
        E(3.6, 9.2, 3.6, 12.4, 9.7, 4.4, F('#cavity')),
        E(3.6, 9.2, 11.6, 12.4, 9.7, 12.4, F('#cavity')),
    ]


def geom_reaction(t):
    """Reaction chamber: glass barrel along +X with three heated bands."""
    return _mount(t) + [
        E(1.4, 5.4, 4.4, 14.6, 12.8, 11.6, F('#lens', up='#lens', down='#lens')),
        E(1.4, 6.4, 4.4, 14.6, 7.2, 11.6, F('#glow')),
        E(1.4, 8.6, 4.4, 14.6, 9.4, 11.6, F('#glow')),
        E(1.4, 10.8, 4.4, 14.6, 11.6, 11.6, F('#glow')),
        E(0.6, 4.8, 3.6, 2.0, 13.4, 12.4, F('#plate')),
        E(14.0, 4.8, 3.6, 15.4, 13.4, 12.4, F('#plate')),
    ]


def geom_euv_source(t):
    """EUV source vessel: drum along +X with a plasma slit and a top nozzle."""
    return _mount(t) + [
        E(1.2, 5.4, 3.8, 14.8, 14.6, 12.2, F('#side', up='#top', down='#bottom')),
        E(0.6, 4.6, 3.2, 1.8, 15.4, 12.8, F('#plate')),
        E(14.2, 4.6, 3.2, 15.4, 15.4, 12.8, F('#plate')),
        E(2.8, 5.7, 3.6, 13.2, 6.3, 3.9, F('#glow')),
        E(2.8, 13.4, 3.6, 13.2, 14.0, 3.9, F('#glow')),
        E(4.4, 14.6, 5.6, 11.6, 16, 10.4, F('#plate', up='#top')),
        E(5.6, 15.6, 6.6, 10.4, 16, 9.4, F('#lens', up='#glow')),
    ]


def geom_euv_collector(t):
    """EUV collector: nested mirror shells narrowing along +X onto an aperture."""
    return _mount(t) + [
        E(0.8, 4.4, 2.6, 3.2, 15.4, 13.4, F('#plate', up='#top', down='#bottom')),
        E(3.2, 5.6, 3.8, 5.6, 14.2, 12.2, F('#plate', up='#top', down='#bottom')),
        E(5.6, 6.8, 4.8, 8.0, 13.0, 11.2, F('#plate', up='#top', down='#bottom')),
        E(8.0, 7.8, 5.8, 10.4, 12.0, 10.2, F('#lens', up='#glow', down='#cavity')),
        E(10.4, 8.6, 6.6, 14.6, 11.2, 9.4, F('#cavity')),
        E(14.6, 7.4, 5.4, 16, 12.4, 10.6, F('#lens')),
    ]


# --- instrument bay (interior modules seen through the observation glass) -----

def _bay_dense():
    """Filled-in internal chassis: rear backing, side columns, deck, rails, spine and
    glow strips. Sits behind the per-module inner machinery so the cavity reads as a
    packed, complex machine rather than an empty dark hole."""
    return [
        # rear backing panel deep in the cavity
        E(2.6, 2.9, 12.0, 13.4, 13.1, 12.5, F('#cavity', up='#cavity', down='#cavity')),
        # two inner columns running front-to-back
        E(2.6, 2.9, 0.7, 3.3, 13.1, 12.0, F('#plate')),
        E(12.7, 2.9, 0.7, 13.4, 13.1, 12.0, F('#plate')),
        # base deck and top rail
        E(2.6, 2.9, 0.7, 13.4, 3.5, 12.0, F('#plate')),
        E(2.6, 12.5, 0.7, 13.4, 13.1, 12.0, F('#plate')),
        # central spine standing on the backing
        E(7.5, 3.5, 11.4, 8.5, 12.5, 12.0, F('#plate')),
        # mid cross-bracket
        E(2.6, 7.6, 10.6, 13.4, 8.2, 11.2, F('#cavity')),
        # vertical glow strips on the backing, left and right
        E(3.4, 3.5, 12.0, 3.8, 12.5, 12.15, F('#glow')),
        E(12.2, 3.5, 12.0, 12.6, 12.5, 12.15, F('#glow')),
        # three thin rear service rails
        E(3.4, 5.0, 12.05, 12.6, 5.3, 12.2, F('#plate')),
        E(3.4, 9.0, 12.05, 12.6, 9.3, 12.2, F('#plate')),
        E(3.4, 11.6, 12.05, 12.6, 11.9, 12.2, F('#plate')),
    ]


def _bay(inner):
    """Closed chassis with a deep front opening: white/dark jambs, dark cavity, machinery inside."""
    els = [
        E(0, 0, 13.0, 16, 16, 16, F('#cavity', up='#top', down='#bottom', east='#side', west='#side', south='#side')),
        E(0, 0, 0, 2.0, 16, 13.0, F('#side', up='#top', down='#bottom', east='#cavity', south='#side')),
        E(14.0, 0, 0, 16, 16, 13.0, F('#side', up='#top', down='#bottom', west='#cavity', south='#side')),
        E(2.0, 13.6, 0, 14.0, 16, 13.0, F('#side', up='#top', down='#cavity', south='#side')),
        E(2.0, 0, 0, 14.0, 2.4, 13.0, F('#side', up='#cavity', down='#bottom', south='#side')),
        E(2.0, 13.1, 0, 14.0, 13.6, 0.6, F('#plate', up='#cavity', down='#cavity')),
        E(2.0, 2.4, 0, 14.0, 2.9, 0.6, F('#plate', up='#cavity', down='#cavity')),
        E(2.0, 2.9, 0, 2.5, 13.1, 0.6, F('#plate', east='#cavity', west='#cavity')),
        E(13.5, 2.9, 0, 14.0, 13.1, 0.6, F('#plate', east='#cavity', west='#cavity')),
        E(3.0, 3.0, 0.1, 13.0, 3.9, 0.65, F('#glow')),
    ]
    els += _bay_dense()
    els += inner()
    return els


def geom_bay_lamp(t):
    return _bay(lambda: [
        E(3.0, 5.2, 3.2, 13.0, 10.6, 11.8, F('#plate', up='#top', down='#bottom')),
        E(3.0, 7.8, 3.2, 13.0, 8.4, 3.45, F('#glow')),
        E(5.4, 4.8, 2.9, 6.2, 11.0, 12.1, F('#top')),
        E(9.8, 4.8, 2.9, 10.6, 11.0, 12.1, F('#top')),
        E(3.4, 10.6, 4.4, 6.6, 13.0, 8.2, F('#plate', up='#top')),
        E(3.9, 10.2, 4.9, 6.1, 10.7, 7.7, F('#glow')),
    ])


def geom_bay_projection(t):
    return _bay(lambda: [
        E(3.0, 3.4, 4.0, 13.0, 6.2, 11.4, F('#plate', up='#top', down='#bottom')),
        E(3.0, 6.8, 4.0, 13.0, 9.6, 11.4, F('#plate', up='#top', down='#bottom')),
        E(3.0, 10.2, 4.0, 13.0, 13.0, 11.4, F('#plate', up='#top', down='#bottom')),
        E(6.2, 3.4, 3.9, 6.9, 13.0, 4.15, F('#glow')),
        E(9.6, 3.4, 3.9, 10.3, 13.0, 4.15, F('#glow')),
    ])


def geom_bay_stage(t):
    return _bay(lambda: [
        E(3.0, 2.9, 2.8, 13.0, 4.4, 12.4, F('#plate', up='#top', down='#bottom')),
        E(5.2, 4.4, 4.6, 10.8, 5.9, 10.9, F('#top', up='#top', down='#bottom')),
        E(6.0, 5.9, 5.4, 10.0, 8.4, 10.1, F('#plate', up='#top')),
        E(6.4, 8.4, 5.8, 9.6, 9.0, 9.7, F('#glow', up='#top')),
        E(3.0, 4.4, 2.8, 3.8, 5.2, 12.4, F('#cavity')),
        E(12.2, 4.4, 2.8, 13.0, 5.2, 12.4, F('#cavity')),
    ])


def geom_bay_reaction(t):
    return _bay(lambda: [
        E(3.0, 4.4, 3.6, 13.0, 11.4, 12.0, F('#lens', up='#lens', down='#lens')),
        E(3.0, 6.0, 3.6, 13.0, 6.7, 12.0, F('#glow')),
        E(3.0, 8.4, 3.6, 13.0, 9.1, 12.0, F('#glow')),
        E(3.0, 10.8, 3.6, 13.0, 11.5, 12.0, F('#glow')),
        E(3.0, 4.0, 3.2, 4.0, 11.8, 12.4, F('#plate')),
        E(12.0, 4.0, 3.2, 13.0, 11.8, 12.4, F('#plate')),
    ])


def geom_bay_bench(t):
    return _bay(lambda: [
        E(3.0, 2.9, 2.8, 13.0, 5.2, 12.4, F('#plate', up='#top', down='#bottom')),
        E(4.2, 5.2, 4.0, 7.2, 9.4, 11.2, F('#plate', up='#top')),
        E(4.7, 8.8, 4.5, 6.7, 9.4, 10.7, F('#glow', up='#top')),
        E(9.2, 5.2, 4.4, 11.8, 6.4, 10.8, F('#top', up='#top')),
        E(9.6, 6.4, 4.8, 11.4, 7.2, 10.4, F('#glow')),
    ])


def geom_bay_drum(t):
    return _bay(lambda: [
        E(3.0, 5.0, 3.4, 13.0, 12.4, 11.9, F('#plate', up='#top', down='#bottom')),
        E(3.0, 5.4, 3.4, 13.0, 5.9, 3.65, F('#glow')),
        E(3.0, 11.5, 3.4, 13.0, 12.0, 3.65, F('#glow')),
        E(6.4, 12.4, 5.0, 9.6, 13.4, 9.6, F('#plate', up='#top')),
        E(6.9, 13.4, 5.5, 9.1, 13.9, 9.1, F('#lens', up='#glow')),
    ])


def geom_bay_collector(t):
    return _bay(lambda: [
        E(3.0, 3.6, 2.8, 5.0, 12.8, 12.4, F('#plate', up='#top', down='#bottom')),
        E(5.0, 4.8, 3.6, 7.0, 11.6, 11.6, F('#plate', up='#top', down='#bottom')),
        E(7.0, 6.0, 4.4, 9.0, 10.4, 10.8, F('#plate', up='#top', down='#bottom')),
        E(9.0, 7.2, 5.4, 11.4, 9.2, 9.8, F('#cavity')),
        E(11.4, 6.6, 4.8, 13.0, 9.8, 10.4, F('#lens', up='#glow')),
    ])


# ---------------------------------------------------------------------------
# block catalog: textures + geometry
# ---------------------------------------------------------------------------

BLOCK_SPECS = {
    'chemical_synthesizer': dict(
        pal='white', accent='optic', flat=True, geom=geom_controller, controller=True),
    'photolithography_machine': dict(
        pal='white', accent='optic', flat=True, geom=geom_controller, controller=True),
    'duv_photolithography_machine': dict(
        pal='white', accent='duv', flat=True, geom=geom_controller, controller=True),
    'euv_photolithography_machine': dict(
        pal='white', accent='euv', flat=True, geom=geom_controller, controller=True),

    # pure white hull: one flat material, only hairline seams
    'lithography_frame': dict(pal='white', flat=True, pure=True, geom=geom_frame),
    'lithography_casing': dict(pal='white', flat=True, pure=True, geom=geom_shell),
    'cleanroom_casing': dict(pal='white', flat=True, pure=True, geom=geom_shell),
    'optical_table': dict(pal='steel', flat=True, geom=geom_bay_bench),
    'observation_window': dict(pal='glass', window=True, geom=geom_window),

    # interface hatches: white housing, one coloured socket
    'wafer_load_port': dict(pal='white', accent='intake', flat=True, geom=geom_port),
    'chemical_inlet_port': dict(pal='white', accent='optic', flat=True, geom=geom_port),
    'product_outlet_port': dict(pal='white', accent='outlet', flat=True, geom=geom_port),
    'energy_inlet_port': dict(pal='white', accent='energy', flat=True, geom=geom_port),

    # standalone lithography crafting CPU: AE2 crafting textures, recoloured per tier
    'lithography_cpu_core_mk1': dict(pal='white', accent='optic', cpu=True, geom=geom_cpu,
                                     side='crafting/unit.png', top='crafting/unit.png',
                                     bottom='crafting/unit_base.png', plate='crafting/unit_base.png',
                                     glow='crafting/unit.png'),
    'lithography_cpu_core_mk2': dict(pal='white', accent='optic', cpu=True, geom=geom_cpu,
                                     side='crafting/unit.png', top='crafting/unit.png',
                                     bottom='crafting/unit_base.png', plate='crafting/unit_base.png',
                                     glow='crafting/unit.png'),
    'lithography_cpu_core_mk3': dict(pal='white', accent='euv', cpu=True, geom=geom_cpu,
                                     side='crafting/unit.png', top='crafting/unit.png',
                                     bottom='crafting/unit_base.png', plate='crafting/unit_base.png',
                                     glow='crafting/unit.png'),
    'lithography_cpu_parallel_mk1': dict(pal='casing', accent='intake', cpu=True, geom=geom_cpu,
                                         side='crafting/accelerator.png', top='crafting/unit.png',
                                         bottom='crafting/unit_base.png', plate='crafting/unit_base.png',
                                         glow='crafting/accelerator.png'),
    'lithography_cpu_parallel_mk2': dict(pal='casing', accent='intake', cpu=True, geom=geom_cpu,
                                         side='crafting/accelerator.png', top='crafting/unit.png',
                                         bottom='crafting/unit_base.png', plate='crafting/unit_base.png',
                                         glow='crafting/accelerator.png'),
    'lithography_cpu_parallel_mk3': dict(pal='casing', accent='optic', cpu=True, geom=geom_cpu,
                                         side='crafting/accelerator.png', top='crafting/unit.png',
                                         bottom='crafting/unit_base.png', plate='crafting/unit_base.png',
                                         glow='crafting/accelerator.png'),
    'lithography_cpu_memory_mk1': dict(pal='steel', accent='optic', cpu=True, geom=geom_cpu,
                                       side='crafting/unit.png', top='crafting/unit.png',
                                       bottom='crafting/unit_base.png', plate='crafting/unit_base.png',
                                       glow='crafting/1k_storage_light.png'),
    'lithography_cpu_memory_mk2': dict(pal='steel', accent='optic', cpu=True, geom=geom_cpu,
                                       side='crafting/unit.png', top='crafting/unit.png',
                                       bottom='crafting/unit_base.png', plate='crafting/unit_base.png',
                                       glow='crafting/16k_storage_light.png'),
    'lithography_cpu_memory_mk3': dict(pal='steel', accent='duv', cpu=True, geom=geom_cpu,
                                       side='crafting/unit.png', top='crafting/unit.png',
                                       bottom='crafting/unit_base.png', plate='crafting/unit_base.png',
                                       glow='crafting/256k_storage_light.png'),
    'lithography_cpu_monitor': dict(pal='steel', accent='outlet', cpu=True, monitor=True, geom=geom_cpu,
                                    side='crafting/monitor_base.png', top='crafting/unit.png',
                                    bottom='crafting/unit_base.png', plate='crafting/monitor_base.png',
                                    glow='crafting/monitor.png'),

    # horizontal optical spine
    'reaction_chamber': dict(pal='optic', flat=True, geom=geom_bay_reaction),
    'mercury_lamp_module': dict(pal='optic', flat=True, geom=geom_bay_lamp),
    'iline_projection_column': dict(pal='optic', flat=True, geom=geom_bay_projection),
    'reticle_stage': dict(pal='steel', flat=True, geom=geom_bay_stage),
    'wafer_stage_unit': dict(pal='steel', flat=True, geom=geom_bay_stage),
    'duv_excimer_module': dict(pal='duv', flat=True, geom=geom_bay_lamp),
    'duv_projection_column': dict(pal='duv', flat=True, geom=geom_bay_projection),
    'euv_source_vessel': dict(pal='euv', flat=True, geom=geom_bay_drum),
    'euv_collector_assembly': dict(pal='euv', flat=True, geom=geom_bay_collector),
    'euv_projection_column': dict(pal='euv', flat=True, geom=geom_bay_projection),
}


def lift(elements, dy):
    out = []
    for el in elements:
        el = json.loads(json.dumps(el))
        el['from'][1] = round(el['from'][1] + dy, 2)
        el['to'][1] = round(el['to'][1] + dy, 2)
        out.append(el)
    return out


def generate(assets: Path, blocks, ns: str):
    tex_dir = assets / 'textures/block'
    model_dir = assets / 'models/block'
    state_dir = assets / 'blockstates'
    for d in (tex_dir, model_dir, state_dir, assets / 'models/item'):
        d.mkdir(parents=True, exist_ok=True)

    # process benches: one white cabinet per station, accent screen per step
    for bid, spec in blocks.items():
        if spec.get('role') == 'station':
            acc_key = ensure_palette(f'st_{bid}', spec['accent'])
            BLOCK_SPECS.setdefault(bid, dict(pal='white', accent=acc_key, station=True, geom=geom_station))

    for bid, spec in BLOCK_SPECS.items():
        pal = spec['pal']
        prefix = bid
        front_img = None
        front_on_img = None

        if spec.get('station'):
            accent = spec['accent']
            textures = {
                'side': pure_panel(252),
                'top': pure_panel(255, plate=True),
                'bottom': pure_panel(240, edge=40),
                'plate': pure_panel(247, plate=True),
                'face': flat_face(pal),
                'glow': flat_glow(accent),
                'lens': flat_glass(accent),
                'cavity': flat_cavity(),
                'front': station_screen(pal, accent, lit=False),
                'front_on': station_screen(pal, accent, lit=True),
            }
            texture_refs = {}
            for key, img in textures.items():
                img.save(tex_dir / f'{prefix}_{key}.png')
                texture_refs[key] = f'{ns}:block/{prefix}_{key}'
            base_tex = {k: v for k, v in texture_refs.items() if not k.endswith('_on')}
            base_tex['particle'] = texture_refs['side']
            els = spec['geom'](base_tex)
            (model_dir / f'{prefix}.json').write_text(json.dumps(model(base_tex, els), indent=2))

            off_tex = dict(base_tex)
            for key in ('side', 'top', 'bottom', 'plate', 'face'):
                dark = dark_variant(textures[key], pal)
                dark.save(tex_dir / f'{prefix}_{key}_off.png')
                off_tex[key] = f'{ns}:block/{prefix}_{key}_off'
            off_tex['front'] = f'{ns}:block/{prefix}_front_off'
            dark_front = dark_variant(textures['front'], pal)
            dark_front.save(tex_dir / f'{prefix}_front_off.png')
            off_tex['particle'] = off_tex['side']
            (model_dir / f'{prefix}_off.json').write_text(json.dumps(model(off_tex, els), indent=2))

            on_tex = dict(base_tex)
            on_tex['front'] = texture_refs['front_on']
            (model_dir / f'{prefix}_on.json').write_text(json.dumps(model(on_tex, els), indent=2))

            variants = {}
            for facing, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
                for formed in ('false', 'true'):
                    for lit in ('false', 'true'):
                        mid = f'{bid}_on' if lit == 'true' else bid
                        variants[f'facing={facing},formed={formed},lit={lit}'] = {
                            'model': f'{ns}:block/{mid}', 'y': y, 'uvlock': True}
            (state_dir / f'{bid}.json').write_text(json.dumps({'variants': variants}, indent=2))
            (assets / 'models/item' / f'{bid}.json').write_text(
                json.dumps({'parent': f'{ns}:block/{bid}'}, indent=2))
            continue

        if spec.get('window'):
            pane = flat_viewport(pal)
            frame_panel = pure_panel(250)
            textures = {
                'glass': pane,
                'front': pane,
                'side': frame_panel, 'top': frame_panel, 'bottom': frame_panel,
                'plate': frame_panel, 'face': frame_panel,
                'cavity': frame_panel, 'glow': frame_panel, 'lens': frame_panel,
            }
            # break particles need something denser than a transparent pane
            textures['particle'] = frame_panel
            front_img = pane
        elif spec.get('flat'):
            accent = spec.get('accent', pal)
            if spec.get('pure'):
                textures = {
                    'side': pure_panel(252),
                    'top': pure_panel(255, plate=True),
                    'bottom': pure_panel(243, edge=40),
                    'plate': pure_panel(250, plate=True),
                    'glow': flat_glow(accent),
                    'lens': flat_glass(accent),
                    'cavity': flat_cavity(),
                    'face': flat_face(accent),
                }
                front_img = textures['side']
                texture_refs = {}
                for key, img in textures.items():
                    img.save(tex_dir / f'{prefix}_{key}.png')
                    texture_refs[key] = f'{ns}:block/{prefix}_{key}'
                front_img.save(tex_dir / f'{prefix}_front.png')
                texture_refs['front'] = f'{ns}:block/{prefix}_front'
                texture_refs['particle'] = texture_refs['side']
                els = spec['geom'](texture_refs)
                m = model(texture_refs, els, spec.get('render_type'))
                (model_dir / f'{prefix}.json').write_text(json.dumps(m, indent=2))
                continue
            textures = {
                'side': flat_panel(pal, seam=True),
                'top': flat_panel(pal, light=0.15, seam=True, lid=True),
                'bottom': flat_panel(pal, dark=-0.34, seam=False),
                'plate': flat_panel(pal, light=0.03, inset=True, seam=True),
                'glow': flat_glow(accent),
                'lens': flat_glass(accent),
                'cavity': flat_cavity(),
                'face': flat_face(accent),
                'vent': flat_vent(),
            }
            if spec.get('controller'):
                textures['display'] = controller_display(pal, accent)
            else:
                textures['display'] = textures['glow']
            if spec.get('controller'):
                textures['side'] = machine_side(pal, accent)
                textures['top'] = machine_top(pal, accent)
                textures['bottom'] = flat_panel(pal, dark=-0.34, seam=False)
                # white cabinet face; the read-outs are separate elements with #display
                front_img = pure_panel(250)
                front_on_img = pure_panel(250)
            else:
                front_img = textures['side']
        else:
            textures = {}
            textures['side'] = tech_texture(spec['side'], pal, crop=(0, 0, 16, 16))
            textures['top'] = tech_texture(spec['top'], pal, crop=(0, 0, 16, 16))
            textures['bottom'] = tech_texture(spec['bottom'], pal, crop=(0, 0, 16, 16))
            if spec.get('plate'):
                textures['plate'] = tech_texture(spec['plate'], pal, crop=(0, 0, 16, 16))
            else:
                textures['plate'] = textures['side']
            if spec.get('lens'):
                textures['lens'] = tech_texture(spec['lens'], pal, crop=(0, 0, 16, 16), bolts=False)
            else:
                textures['lens'] = textures['top']
            if spec.get('face'):
                textures['face'] = tech_texture(spec['face'], pal, crop=(0, 0, 16, 16))
            else:
                textures['face'] = textures['side']
            glow_src = spec.get('glow') or spec['top']
            glow_pal = spec.get('accent', pal)
            textures['glow'] = recolor(ae2_texture(glow_src, (0, 0, 16, 16)), PALETTES[glow_pal], 1.6)
            textures['glow'] = textures['glow'].resize((32, 32), Image.NEAREST)
            cav = recolor(ae2_texture('generics/side.png', (0, 0, 16, 16)), PALETTES['steel'], 0.4)
            textures['cavity'] = dark_variant(cav.resize((32, 32), Image.NEAREST), 'steel')
            if spec.get('front'):
                front_img = tech_texture(spec['front'], pal, crop=(0, 0, 16, 16))

        texture_refs = {}
        for key, img in textures.items():
            name = f'{prefix}_{key}'
            img.save(tex_dir / f'{name}.png')
            texture_refs[key] = f'{ns}:block/{name}'

        if front_img is not None:
            front_img.save(tex_dir / f'{prefix}_front.png')
            texture_refs['front'] = f'{ns}:block/{prefix}_front'
            if front_on_img is not None:
                front_on = front_on_img
            else:
                front_on = recolor(ae2_texture(spec.get('front', 'energy_cell_0.png'), (0, 0, 16, 16)),
                                   PALETTES[pal], 1.8).resize((32, 32), Image.NEAREST)
                front_on = panel_detail(front_on, PALETTES[pal])
            front_on.save(tex_dir / f'{prefix}_front_on.png')
            texture_refs['front_on'] = f'{ns}:block/{prefix}_front_on'
        else:
            texture_refs['front'] = texture_refs['side']
            texture_refs['front_on'] = texture_refs['glow']

        model_textures = dict(texture_refs)
        model_textures.setdefault('particle', texture_refs['side'])
        elements = spec['geom'](texture_refs)
        if spec.get('lift'):
            elements = lift(elements, spec['lift'])
        render_type = 'minecraft:translucent' if spec.get('window') else None
        base = model(model_textures, elements, render_type, ambient_occlusion=not spec.get('window'))
        (model_dir / f'{bid}.json').write_text(json.dumps(base, indent=2))

        if spec.get('cpu'):
            # powered CPUs light their status bar, exactly like AE2 crafting units
            glow_img = textures['glow'].convert('RGBA')
            bright = Image.blend(glow_img, Image.new('RGBA', glow_img.size, (255, 255, 255, 255)), 0.45)
            bright = panel_detail(bright, PALETTES[spec.get('accent', pal)])
            bright.save(tex_dir / f'{bid}_glow_on.png')
            on_tex = dict(model_textures)
            on_tex['glow'] = f'{ns}:block/{bid}_glow_on'
            (model_dir / f'{bid}_on.json').write_text(json.dumps(model(on_tex, elements), indent=2))
            variants = {}
            facings = [('north', {}), ('east', {'y': 90}), ('south', {'y': 180}), ('west', {'y': 270}),
                       ('up', {'x': -90}), ('down', {'x': 90})] if spec.get('monitor') else [('', {})]
            for facing, rot in facings:
                for formed in ('false', 'true'):
                    for powered in ('false', 'true'):
                        mid = f'{bid}_on' if powered == 'true' else bid
                        entry = {'model': f'{ns}:block/{mid}'}
                        entry.update(rot)
                        if facing:
                            key = f'facing={facing},formed={formed},powered={powered}'
                        else:
                            key = f'formed={formed},powered={powered}'
                        variants[key] = entry
            (state_dir / f'{bid}.json').write_text(json.dumps({'variants': variants}, indent=2))
            (assets / 'models/item' / f'{bid}.json').write_text(
                json.dumps({'parent': f'{ns}:block/{bid}'}, indent=2))
            continue

        if spec.get('controller'):
            off_tex = dict(model_textures)
            for key, img in textures.items():
                dark = dark_variant(img, pal)
                dark.save(tex_dir / f'{prefix}_{key}_off.png')
                off_tex[key] = f'{ns}:block/{prefix}_{key}_off'
            if front_img is not None:
                src = front_img if spec.get('flat') else tech_texture(spec['front'], pal)
                tex_front_off = dark_variant(src, pal)
                tex_front_off.save(tex_dir / f'{prefix}_front_off.png')
                off_tex['front'] = f'{ns}:block/{prefix}_front_off'
                off_tex['front_on'] = off_tex['front']
            off_tex['particle'] = off_tex['side']
            (model_dir / f'{bid}_off.json').write_text(json.dumps(model(off_tex, elements), indent=2))

            on_tex = dict(model_textures)
            on_tex['front'] = texture_refs['front_on']
            (model_dir / f'{bid}_on.json').write_text(json.dumps(model(on_tex, elements), indent=2))

            variants = {}
            for facing, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
                for formed in ('false', 'true'):
                    for lit in ('false', 'true'):
                        if formed == 'false':
                            mid = f'{bid}_off'
                        else:
                            mid = f'{bid}_on' if lit == 'true' else bid
                        variants[f'facing={facing},formed={formed},lit={lit}'] = {
                            'model': f'{ns}:block/{mid}', 'y': y, 'uvlock': True}
            (state_dir / f'{bid}.json').write_text(json.dumps({'variants': variants}, indent=2))
        else:
            # structural parts and ports can be turned with the machine
            variants = {f'facing={facing}': {'model': f'{ns}:block/{bid}', 'y': y, 'uvlock': True}
                        for facing, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270))}
            (state_dir / f'{bid}.json').write_text(json.dumps({'variants': variants}, indent=2))

        (assets / 'models/item' / f'{bid}.json').write_text(
            json.dumps({'parent': f'{ns}:block/{bid}'}, indent=2))
