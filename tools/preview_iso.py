"""Isometric previewer for the mod's block models.

Projects the axis-aligned cuboids of a block model with a painter's algorithm and maps the
real 32x32 textures onto each visible face, so texture changes can be judged before launch.
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'src/main/resources/assets/ae2lithography'
NS = 'ae2lithography'

TEX_CACHE = {}


def tex(ref):
    key = ref.split(':')[-1]
    if key in TEX_CACHE:
        return TEX_CACHE[key]
    name = ref.split(':')[-1].replace('/', '/')
    path = ASSETS / 'textures' / (name + '.png')
    if not path.exists():
        img = Image.new('RGBA', (32, 32), (150, 150, 150, 255))
    else:
        img = Image.open(path).convert('RGBA').resize((64, 64), Image.NEAREST)
    TEX_CACHE[key] = img
    return img


def shade(img, f):
    if f >= 1.0:
        return img
    a = img.split()[3]
    out = img.convert('RGB').point(lambda c: int(c * f)).convert('RGBA')
    out.putalpha(a)
    return out


def project(p, s, ox, oy):
    x, y, z = p
    cx = (x - z) * math.cos(math.radians(30))
    cy = (x + z) * math.sin(math.radians(30)) - y
    return (ox + cx * s, oy + cy * s)


def face_quad(el, face):
    x0, y0, z0 = el['from']
    x1, y1, z1 = el['to']
    if face == 'up':
        return [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]
    if face == 'south':
        return [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    if face == 'east':
        return [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)]
    raise ValueError(face)


SHADE = {'up': 1.0, 'south': 0.80, 'east': 0.66}
FACE_ORDER = ('up', 'south', 'east')


SWAP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east',
        'up': 'up', 'down': 'down'}


def rotate180(elements):
    """Yaw the model so its north-facing front looks at the camera."""
    out = []
    for el in elements:
        x0, y0, z0 = el['from']
        x1, y1, z1 = el['to']
        faces = {SWAP[k]: v for k, v in el.get('faces', {}).items()}
        out.append({'from': [16 - x1, y0, 16 - z1], 'to': [16 - x0, y1, 16 - z0], 'faces': faces})
    return out


def render(block, out_path, size=760, scale=17.0):
    model_path = ASSETS / 'models/block' / f'{block}.json'
    model = json.loads(model_path.read_text())
    textures = model['textures']
    elements = model.get('elements', [])

    canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    from PIL import ImageDraw
    bg = ImageDraw.Draw(canvas)
    bg.rounded_rectangle([0, 0, size - 1, size - 1], radius=44, fill=(12, 18, 26, 255))

    elements = rotate180(elements)
    items = []
    for el in elements:
        faces = el.get('faces', {})
        for face in FACE_ORDER:
            if face not in faces:
                continue
            ref = faces[face].get('texture', '#side')
            if ref.startswith('#'):
                ref = textures.get(ref[1:], '')
            if not ref:
                continue
            quad = face_quad(el, face)
            depth = sum((p[0] + p[1] * 0.8 + p[2]) for p in quad) / 4.0
            items.append((depth, face, quad, ref))
    items.sort(key=lambda it: it[0])

    ox = size * 0.5
    oy = size * 0.62
    for _, face, quad, ref in items:
        pts = [project(p, scale, ox, oy) for p in quad]
        src = shade(tex(ref), SHADE[face])
        warped = warp_quad(src, pts, size)
        canvas = Image.alpha_composite(canvas, warped)

    canvas.convert('RGB').save(out_path)
    print('rendered', out_path)


def warp_quad(src, pts, size):
    """Affine-maps the texture square onto a screen-space parallelogram."""
    w, h = src.size
    (ox, oy) = pts[0]
    ux, uy = pts[1][0] - ox, pts[1][1] - oy
    vx, vy = pts[3][0] - ox, pts[3][1] - oy
    det = ux * vy - vx * uy
    if abs(det) < 1e-9:
        return Image.new('RGBA', (size, size), (0, 0, 0, 0))
    # inverse of [[ux, vx], [uy, vy]]
    i00, i01 = vy / det, -vx / det
    i10, i11 = -uy / det, ux / det
    a, b = w * i00, w * i01
    d, e = h * i10, h * i11
    c = -a * ox - b * oy
    f = -d * ox - e * oy
    return src.transform((size, size), Image.AFFINE, (a, b, c, d, e, f), Image.BILINEAR,
                         fillcolor=(0, 0, 0, 0))


if __name__ == '__main__':
    targets = sys.argv[1:] or ['photolithography_machine', 'spin_coater', 'lithography_casing']
    for i, name in enumerate(targets):
        render(name, str(ROOT / f'docs/iso_{name}.png'))
