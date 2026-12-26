#!/usr/bin/env python3
"""Generate textures, models, lang, recipes, docs and item/fluid registries."""
from __future__ import annotations

import colorsys
import io
import json
import math
import random
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import define_content as C  # noqa: E402

ROOT = C.ROOT
ASSETS = C.ASSETS
DATA = C.DATA
JAVA = C.JAVA
DOCS = C.DOCS
NS = C.NS
ITEMS = C.ITEMS
FLUIDS = C.FLUIDS
RECIPES = C.RECIPES
FAMILIES = C.FAMILIES
ROOT = C.ROOT

for d in [ASSETS, DATA, JAVA / 'registry', DOCS]:
    d.mkdir(parents=True, exist_ok=True)
for sub in ['textures/item', 'textures/block', 'models/item', 'models/block', 'blockstates', 'lang']:
    (ASSETS / sub).mkdir(parents=True, exist_ok=True)
for sub in ['crafting', 'lithography', 'chemical']:
    (DATA / 'recipe' / sub).mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Colour utilities
# ---------------------------------------------------------------------------

def rgba(h, a=255):
    if isinstance(h, (tuple, list)):
        return (h[0], h[1], h[2], a if len(h) < 4 else h[3])
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shade(h, f):
    r, g, b, a = rgba(h) if isinstance(h, str) else h
    if f >= 0:
        r, g, b = [int(c + (255 - c) * f) for c in (r, g, b)]
    else:
        r, g, b = [int(c * (1 + f)) for c in (r, g, b)]
    return (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)), a)


def outline(h):
    return shade(h, -0.62)


def new_img():
    return Image.new('RGBA', (16, 16), (0, 0, 0, 0))


def P(img, x, y, c):
    if 0 <= x < 16 and 0 <= y < 16:
        if isinstance(c, str):
            c = rgba(c)
        img.putpixel((x, y), c)


def rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            P(img, x, y, c)


def border(img, x0, y0, x1, y1, c):
    for x in range(x0, x1 + 1):
        P(img, x, y0, c); P(img, x, y1, c)
    for y in range(y0, y1 + 1):
        P(img, x0, y, c); P(img, x1, y, c)


def line(img, x0, y0, x1, y1, c):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        P(img, round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c)


def ellipse(img, x0, y0, x1, y1, c):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = max((x1 - x0) / 2, 0.5), max((y1 - y0) / 2, 0.5)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.05:
                P(img, x, y, c)


def poly(img, pts, c):
    mask = Image.new('L', (16, 16), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    for y in range(16):
        for x in range(16):
            if mask.getpixel((x, y)):
                P(img, x, y, c)


# ---------------------------------------------------------------------------
# Item sprites
# ---------------------------------------------------------------------------

def draw_powder(img, col, acc, seed):
    rnd = random.Random(seed)
    dark = outline(col)
    # mound
    for x in range(3, 13):
        top = 8 + int(2.5 * abs(x - 7.5) / 4.5) - (1 if x in (6, 7, 8) else 0)
        for y in range(top, 14):
            c = shade(col, rnd.uniform(-0.12, 0.12))
            if y == top:
                c = shade(col, 0.22)
            if y == 13:
                c = dark
            P(img, x, y, c)
    P(img, 3, 14, dark); P(img, 12, 14, dark)
    for _ in range(4):
        P(img, rnd.randint(5, 10), rnd.randint(8, 11), acc)


def draw_ingot(img, col, acc, seed):
    dark = outline(col)
    poly(img, [(3, 6), (12, 6), (14, 11), (2, 11)], dark)
    poly(img, [(4, 6), (12, 6), (13, 10), (3, 10)], col)
    poly(img, [(5, 4), (11, 4), (12, 6), (4, 6)], shade(col, 0.28))
    line(img, 4, 7, 12, 7, acc)
    line(img, 5, 8, 11, 8, shade(col, 0.1))
    line(img, 3, 11, 13, 11, dark)


def draw_chunk(img, col, acc, seed):
    dark = outline(col)
    poly(img, [(4, 4), (8, 2), (12, 4), (13, 9), (10, 13), (5, 12), (3, 8)], dark)
    poly(img, [(5, 5), (8, 3), (11, 5), (12, 9), (9, 12), (5, 11), (4, 8)], col)
    poly(img, [(5, 5), (8, 3), (9, 6), (5, 8)], shade(col, 0.25))
    P(img, 10, 9, acc); P(img, 7, 10, acc); P(img, 6, 7, acc)


def draw_wafer(img, col, acc, seed):
    dark = outline(col)
    ellipse(img, 2, 2, 13, 13, dark)
    ellipse(img, 3, 3, 12, 12, col)
    # wafer notch & sheen
    P(img, 7, 13, (0, 0, 0, 0)); P(img, 8, 13, (0, 0, 0, 0)); P(img, 7, 12, dark); P(img, 8, 12, dark)
    line(img, 5, 6, 9, 4, acc)
    line(img, 5, 8, 11, 5, shade(col, 0.35))
    line(img, 5, 10, 10, 8, shade(col, 0.15))
    # die grid faint
    for k in range(5, 12, 2):
        P(img, k, 9, shade(col, -0.25)); P(img, 9, k - 2, shade(col, -0.25))


def draw_die(img, col, acc, seed):
    dark = outline(col)
    rect(img, 3, 3, 12, 12, dark)
    rect(img, 4, 4, 11, 11, col)
    rect(img, 6, 6, 9, 9, shade(col, -0.3))
    rect(img, 7, 7, 8, 8, acc)
    for k in range(4, 12, 2):
        P(img, k, 2, '#f2d27a'); P(img, k, 13, '#f2d27a'); P(img, 2, k, '#f2d27a'); P(img, 13, k, '#f2d27a')
    line(img, 4, 4, 5, 4, shade(col, 0.45))


def draw_crucible(img, col, acc, seed):
    dark = outline(col)
    poly(img, [(2, 5), (13, 5), (11, 13), (4, 13)], dark)
    poly(img, [(3, 6), (12, 6), (10, 12), (5, 12)], col)
    rect(img, 2, 4, 13, 5, shade(col, 0.35))
    line(img, 2, 4, 13, 4, dark)
    P(img, 4, 4, acc); P(img, 9, 4, acc)
    line(img, 4, 8, 5, 11, shade(col, 0.25))


def draw_droplet(img, col, acc, seed):
    dark = outline(col)
    ellipse(img, 5, 6, 11, 13, dark)
    ellipse(img, 6, 7, 10, 12, col)
    poly(img, [(8, 2), (10, 7), (6, 7)], dark)
    poly(img, [(8, 3), (9, 7), (7, 7)], shade(col, 0.2))
    P(img, 7, 9, acc); P(img, 7, 10, acc); P(img, 8, 11, shade(col, -0.25))


def draw_cylinder(img, col, acc, seed):
    dark = outline(col)
    rect(img, 5, 3, 10, 14, dark)
    rect(img, 6, 4, 9, 13, col)
    rect(img, 6, 2, 9, 3, dark)
    rect(img, 7, 1, 8, 2, shade(col, 0.4))
    rect(img, 6, 5, 9, 7, acc)
    rect(img, 6, 10, 9, 11, shade(col, -0.3))
    line(img, 6, 4, 6, 13, shade(col, 0.3))
    P(img, 12, 6, shade(col, -0.2)); P(img, 12, 9, shade(col, -0.2))


def draw_glass(img, col, acc, seed):
    dark = outline(col)
    rect(img, 2, 3, 13, 13, dark)
    rect(img, 3, 4, 12, 12, rgba(col, 170) if isinstance(col, str) else col)
    line(img, 4, 11, 9, 5, acc)
    line(img, 7, 11, 11, 6, shade(col, 0.4))
    rect(img, 3, 4, 12, 12, shade(col, -0.2)) if False else None
    border(img, 3, 4, 12, 12, rgba(shade(col, 0.35)))
    P(img, 4, 5, acc)


def draw_lens(img, col, acc, seed):
    dark = outline(col)
    ellipse(img, 1, 1, 14, 14, dark)
    ellipse(img, 2, 2, 13, 13, col)
    ellipse(img, 4, 3, 11, 12, shade(col, 0.25))
    ellipse(img, 6, 5, 10, 11, shade(col, 0.12))
    line(img, 5, 7, 8, 4, acc)
    P(img, 4, 10, shade(col, -0.35)); P(img, 11, 5, shade(col, 0.45))
    border(img, 3, 3, 12, 12, shade(col, -0.25)) if False else None


def draw_mirror(img, col, acc, seed):
    dark = outline(col)
    ellipse(img, 1, 2, 14, 13, dark)
    ellipse(img, 2, 3, 13, 12, col)
    line(img, 4, 8, 9, 4, acc)
    line(img, 5, 10, 11, 5, shade(col, 0.38))
    line(img, 4, 5, 4, 8, shade(col, 0.25))
    P(img, 9, 10, shade(col, -0.35))


def draw_mask(img, col, acc, seed):
    dark = outline(col)
    rect(img, 2, 3, 13, 13, dark)
    rect(img, 3, 4, 12, 12, col)
    rect(img, 5, 5, 10, 10, shade(col, -0.35))
    for y in (6, 8):
        for x in (6, 8, 10):
            P(img, x, y, acc)
    P(img, 4, 4, shade(col, 0.4)); P(img, 11, 11, shade(col, 0.25))


def draw_sheet(img, col, acc, seed):
    dark = outline(col)
    rect(img, 2, 3, 13, 12, dark)
    rect(img, 3, 4, 12, 11, rgba(col, 150))
    border(img, 3, 4, 12, 11, rgba(shade(col, 0.45)))
    line(img, 5, 10, 10, 5, acc)
    P(img, 10, 10, shade(col, 0.35)); P(img, 11, 9, shade(col, 0.35))


def draw_frame(img, col, acc, seed):
    dark = outline(col)
    border(img, 2, 2, 13, 13, dark)
    border(img, 3, 3, 12, 12, col)
    border(img, 4, 4, 11, 11, dark)
    border(img, 5, 5, 10, 10, shade(col, 0.22))
    P(img, 2, 2, acc); P(img, 13, 2, acc); P(img, 2, 13, acc); P(img, 13, 13, acc)


def draw_rail(img, col, acc, seed):
    dark = outline(col)
    for i in range(2, 13):
        P(img, i + 1, 13 - i, dark); P(img, i + 2, 13 - i, col); P(img, i + 3, 13 - i, dark)
        if i % 3 == 0:
            P(img, i, 13 - i, acc); P(img, i + 1, 13 - i, acc)
    line(img, 3, 13, 13, 3, shade(col, 0.4))


def draw_generic_module(img, col, acc, seed):
    dark = outline(col)
    rect(img, 2, 3, 13, 12, dark)
    rect(img, 3, 4, 12, 11, col)
    rect(img, 5, 5, 9, 9, shade(col, -0.35))
    rect(img, 6, 6, 8, 8, acc)
    rect(img, 10, 6, 11, 9, shade(col, 0.35))
    for x in (4, 7, 11):
        P(img, x, 13, '#f2d27a'); P(img, x, 2, '#f2d27a')
    P(img, 3, 4, shade(col, 0.45))


def draw_gem(img, col, acc, seed):
    dark = outline(col)
    poly(img, [(8, 2), (13, 8), (8, 13), (3, 8)], dark)
    poly(img, [(8, 3), (12, 8), (8, 12), (4, 8)], col)
    poly(img, [(8, 3), (12, 8), (8, 8), (4, 8)], shade(col, -0.25))
    poly(img, [(8, 8), (12, 8), (8, 12), (4, 8)], shade(col, 0.15))
    P(img, 7, 5, acc); P(img, 6, 6, acc); P(img, 8, 6, acc); P(img, 8, 8, acc)
    P(img, 8, 10, shade(col, 0.35))
    P(img, 3, 8, dark); P(img, 13, 8, dark); P(img, 8, 2, dark); P(img, 8, 13, dark)


def draw_pump(img, col, acc, seed):
    dark = outline(col)
    ellipse(img, 3, 3, 12, 12, dark)
    ellipse(img, 4, 4, 11, 11, col)
    ellipse(img, 6, 6, 9, 9, shade(col, -0.35))
    ellipse(img, 7, 7, 8, 8, acc)
    for a in range(0, 360, 45):
        x = round(7.5 + 4.5 * math.cos(math.radians(a))); y = round(7.5 + 4.5 * math.sin(math.radians(a)))
        P(img, x, y, accent if False else acc)
    line(img, 4, 4, 7, 4, shade(col, 0.4))


def draw_gauge(img, col, acc, seed):
    dark = outline(col)
    ellipse(img, 2, 2, 13, 13, dark)
    ellipse(img, 3, 3, 12, 12, col)
    ellipse(img, 5, 5, 10, 10, shade(col, 0.3))
    line(img, 8, 8, 11, 5, acc)
    P(img, 8, 8, dark)
    rect(img, 7, 13, 8, 14, dark)


def draw_pipe(img, col, acc, seed):
    dark = outline(col)
    rect(img, 2, 6, 13, 10, dark)
    rect(img, 3, 7, 12, 9, col)
    rect(img, 2, 5, 4, 11, dark); rect(img, 11, 5, 13, 11, dark)
    rect(img, 3, 6, 3, 10, shade(col, 0.35)); rect(img, 12, 6, 12, 10, shade(col, 0.35))
    line(img, 5, 8, 10, 8, acc)
    P(img, 6, 5, shade(col, -0.2)); P(img, 10, 11, shade(col, -0.2))


def draw_filter(img, col, acc, seed):
    dark = outline(col)
    rect(img, 3, 2, 12, 13, dark)
    rect(img, 4, 3, 11, 12, col)
    for y in range(4, 12, 2):
        for x in range(5, 11):
            P(img, x, y, acc if (x + y) % 2 else shade(col, -0.25))
    border(img, 4, 3, 11, 12, shade(col, 0.2))


def draw_arm(img, col, acc, seed):
    dark = outline(col)
    line(img, 3, 12, 8, 8, dark); line(img, 3, 11, 8, 7, col)
    line(img, 8, 8, 12, 6, dark); line(img, 8, 7, 12, 5, col)
    ellipse(img, 2, 10, 5, 13, dark); ellipse(img, 3, 11, 4, 12, acc)
    line(img, 11, 6, 13, 9, dark); line(img, 10, 6, 12, 9, acc)
    P(img, 13, 9, acc); P(img, 12, 10, acc)


def draw_target(img, col, acc, seed):
    dark = outline(col)
    rect(img, 3, 3, 12, 12, dark)
    rect(img, 4, 4, 11, 11, col)
    border(img, 6, 6, 9, 9, acc)
    line(img, 7, 1, 7, 4, dark); line(img, 8, 1, 8, 4, dark)
    line(img, 7, 11, 7, 14, dark); line(img, 8, 11, 8, 14, dark)
    line(img, 1, 7, 4, 7, dark); line(img, 1, 8, 4, 8, dark)
    line(img, 11, 7, 14, 7, dark); line(img, 11, 8, 14, 8, dark)
    P(img, 7, 7, '#ffffff'); P(img, 8, 8, '#ffffff')


def draw_pcb_blank(img, col, acc, seed):
    dark = outline(col)
    rect(img, 2, 3, 13, 12, dark)
    rect(img, 3, 4, 12, 11, acc)
    border(img, 3, 4, 12, 11, shade(acc, 0.3))
    line(img, 4, 7, 11, 7, shade(acc, -0.25))
    line(img, 4, 9, 11, 9, shade(acc, 0.15))
    P(img, 3, 4, shade(acc, 0.55)); P(img, 12, 11, shade(acc, -0.3))


def draw_pcb(img, col, acc, seed):
    dark = outline(col)
    rect(img, 1, 2, 14, 13, dark)
    rect(img, 2, 3, 13, 12, col)
    # traces
    line(img, 3, 5, 6, 5, shade(col, 0.15)); line(img, 6, 5, 6, 7, shade(col, 0.15)); line(img, 6, 7, 4, 7, shade(col, 0.15))
    line(img, 10, 10, 12, 10, shade(col, 0.15)); line(img, 12, 10, 12, 8, shade(col, 0.15)); line(img, 12, 8, 10, 8, shade(col, 0.15))
    rect(img, 7, 6, 10, 9, acc)
    rect(img, 8, 7, 9, 8, shade(acc, -0.55))
    for x in (2, 4, 7, 10, 13):
        P(img, x, 2, '#f2d27a'); P(img, x, 13, '#f2d27a')
    P(img, 2, 3, shade(col, 0.4)); P(img, 3, 4, shade(col, 0.25))


def draw_board(img, col, acc, seed, family=None, level=1):
    draw_pcb(img, col, acc, seed)
    # family marker in chip
    marker = {
        'controller': [(8, 7), (9, 7), (8, 8), (9, 8)], 'drive': [(8, 7), (9, 7), (8, 8)],
        'crafting': [(7, 8), (8, 7), (9, 8), (10, 8)], 'pattern_provider': [(7, 7), (10, 7), (7, 8), (10, 8)],
        'interface': [(8, 7), (9, 7), (7, 8), (10, 8)], 'molecular_assembler': [(7, 7), (9, 7), (8, 8), (8, 7)],
        'inscriber': [(8, 6), (8, 7), (8, 8), (8, 9)], 'charger': [(8, 6), (7, 7), (8, 8), (9, 9)],
        'energy': [(7, 8), (8, 7), (9, 8), (10, 8), (8, 9)], 'io_port': [(7, 7), (7, 8), (8, 8), (9, 8), (10, 7), (10, 8)],
        'spatial_io': [(7, 7), (10, 7), (7, 9), (10, 9), (8, 8), (9, 8)], 'wireless': [(8, 9), (7, 8), (8, 7), (9, 8)],
        'growth_accelerator': [(8, 6), (7, 8), (9, 8)], 'condenser': [(10, 7), (9, 7), (8, 8), (7, 8), (6, 9)],
        'crystal_resonance': [(8, 6), (6, 8), (10, 8), (8, 10)],
    }.get(family, [(8, 7), (9, 8)])
    for (x, y) in marker:
        P(img, x, y, '#f5fbff')
    # mark pips, top-right rim
    for i in range(level):
        rect(img, 11 - i * 2, 3, 12 - i * 2, 4, '#fff3b0')


def draw_book(img, col, acc, seed):
    dark = outline(col)
    rect(img, 3, 2, 12, 14, dark)
    rect(img, 4, 3, 11, 13, col)
    rect(img, 3, 2, 4, 14, shade(col, -0.25))
    rect(img, 7, 5, 9, 8, acc)
    line(img, 7, 10, 10, 10, shade(col, 0.5)); line(img, 7, 11, 9, 11, shade(col, 0.35))
    P(img, 5, 3, shade(col, 0.35))


def draw_meter(img, col, acc, seed):
    dark = outline(col)
    rect(img, 3, 2, 12, 12, dark)
    rect(img, 4, 3, 11, 11, col)
    rect(img, 5, 4, 10, 7, shade(col, -0.65))
    line(img, 6, 6, 8, 4, acc); P(img, 8, 4, acc)
    rect(img, 5, 9, 6, 9, acc); rect(img, 8, 9, 10, 9, shade(col, 0.4))
    line(img, 12, 11, 14, 14, '#d7dde5'); line(img, 10, 12, 12, 14, '#d7dde5')
    P(img, 14, 14, '#ff6b6b')


def draw_tweezers(img, col, acc, seed):
    dark = outline(col)
    for off in (0, 2):
        for i in range(4, 14):
            P(img, i, 15 - i + off - 1, dark); P(img, i, 15 - i + off, col)
    P(img, 3, 12, acc); P(img, 4, 12, acc); P(img, 3, 13, acc)
    P(img, 13, 3, acc)


def _tool_handle(img, col, x0, y0, x1, y1):
    h = shade(col, -0.55)
    line(img, x0, y0, x1, y1, h)
    line(img, x0 + 1, y0, x1 + 1, y1, shade(col, -0.25))


def draw_pickaxe(img, col, acc, seed):
    dark = outline(col)
    _tool_handle(img, col, 4, 13, 8, 8)
    for x in range(3, 13):
        P(img, x, 4, dark)
    for x in range(4, 12):
        P(img, x, 5, col)
    P(img, 3, 5, dark); P(img, 12, 5, dark)
    P(img, 3, 6, dark); P(img, 12, 6, dark)
    P(img, 4, 4, acc); P(img, 11, 4, acc)


def draw_axe(img, col, acc, seed):
    dark = outline(col)
    _tool_handle(img, col, 4, 13, 9, 7)
    poly(img, [(8, 3), (12, 4), (12, 8), (8, 9), (7, 6)], dark)
    poly(img, [(9, 4), (11, 5), (11, 7), (8, 8), (8, 6)], col)
    P(img, 10, 5, acc); P(img, 9, 4, acc)


def draw_shovel(img, col, acc, seed):
    dark = outline(col)
    _tool_handle(img, col, 7, 8, 7, 13)
    poly(img, [(5, 3), (9, 3), (10, 6), (7, 8), (4, 6)], dark)
    poly(img, [(6, 4), (8, 4), (9, 6), (7, 7), (5, 6)], col)
    P(img, 7, 4, acc)


def draw_hoe(img, col, acc, seed):
    dark = outline(col)
    _tool_handle(img, col, 7, 7, 7, 13)
    for x in range(3, 12):
        P(img, x, 4, dark)
    for x in range(4, 11):
        P(img, x, 5, col)
    P(img, 3, 5, dark); P(img, 11, 5, dark)
    P(img, 5, 4, acc); P(img, 9, 4, acc)


def draw_sword(img, col, acc, seed):
    dark = outline(col)
    _tool_handle(img, col, 7, 10, 7, 13)
    poly(img, [(7, 2), (8, 2), (8, 9), (7, 9)], dark)
    P(img, 7, 3, col); P(img, 7, 5, col); P(img, 7, 7, col)
    P(img, 7, 3, acc)
    rect(img, 5, 9, 9, 10, dark)
    P(img, 5, 9, shade(col, -0.3)); P(img, 9, 9, shade(col, -0.3))


def draw_carrier(img, col, acc, seed):
    dark = outline(col)
    rect(img, 2, 6, 13, 12, dark)
    rect(img, 3, 7, 12, 11, col)
    for x in (4, 7, 10):
        ellipse(img, x, 8, x + 2, 10, shade(col, 0.4))
        P(img, x + 1, 9, dark)
    rect(img, 2, 5, 13, 6, shade(col, 0.35))
    P(img, 2, 5, dark); P(img, 13, 5, dark)


def draw_pod(img, col, acc, seed):
    dark = outline(col)
    rect(img, 3, 3, 12, 13, dark)
    rect(img, 4, 4, 11, 12, col)
    rect(img, 5, 5, 10, 8, shade(col, 0.35))
    rect(img, 6, 6, 9, 7, acc)
    line(img, 5, 10, 10, 10, shade(col, -0.3))
    rect(img, 7, 1, 8, 3, dark)


VANILLA_BUCKET = Path(__file__).resolve().parent / 'assets' / 'water_bucket.png'


def draw_bucket(img, col, acc, seed, fluid_col):
    """Vanilla water-bucket sprite with the water band tinted to the fluid colour."""
    base = Image.open(VANILLA_BUCKET).convert('RGBA')
    px = base.load()
    fr, fg, fb = rgba(fluid_col)[:3]
    water_lum = 96.2
    out = Image.new('RGBA', base.size)
    op = out.load()
    for y in range(base.size[1]):
        for x in range(base.size[0]):
            r, g, b, a = px[x, y]
            if a == 0:
                op[x, y] = (0, 0, 0, 0)
            elif b > r + 25 and b > g + 10:
                lum = 0.299 * r + 0.587 * g + 0.114 * b
                k = lum / water_lum
                op[x, y] = (min(255, int(fr * k)), min(255, int(fg * k)), min(255, int(fb * k)), a)
            else:
                op[x, y] = (r, g, b, a)
    img.alpha_composite(out)


KIND_FUNCS = {
    'powder': draw_powder, 'ingot': draw_ingot, 'chunk': draw_chunk, 'wafer': draw_wafer, 'die': draw_die,
    'crucible': draw_crucible, 'droplet': draw_droplet, 'cylinder': draw_cylinder, 'glass': draw_glass,
    'lens': draw_lens, 'mirror': draw_mirror, 'mask': draw_mask, 'sheet': draw_sheet, 'frame': draw_frame,
    'rail': draw_rail, 'pump': draw_pump, 'gauge': draw_gauge, 'pipe': draw_pipe, 'filter': draw_filter,
    'arm': draw_arm, 'target': draw_target, 'pcb_blank': draw_pcb_blank, 'pcb': draw_pcb,
    'book': draw_book, 'meter': draw_meter, 'tweezers': draw_tweezers, 'carrier': draw_carrier, 'pod': draw_pod,
    'pickaxe': draw_pickaxe, 'axe': draw_axe, 'shovel': draw_shovel, 'hoe': draw_hoe, 'sword': draw_sword,
    'gem': draw_gem,
}


# --- AE2 derived item icons -------------------------------------------------
# Every icon starts from an Applied Energistics 2 item texture and is recoloured,
# so the whole item catalogue shares AE2's pixel language.

AE2_JAR = ROOT / '.research/ae2.jar'
_AE2_ICONS = {}

KIND_BASE = {
    'powder': 'certus_quartz_dust',
    'chunk': 'silicon',
    'ingot': 'silicon',
    'droplet': 'paint_ball',
    'wafer': 'printed_silicon',
    'die': 'logic_processor',
    'pcb': 'logic_processor',
    'pcb_blank': 'blank_pattern',
    'board': 'logic_processor',
    'mask': 'blank_pattern',
    'lens': 'cell_component_1k',
    'mirror': 'cell_component_1k',
    'glass': 'printed_silicon',
    'sheet': 'printed_silicon',
    'cylinder': 'fluid_cell_housing',
    'pump': 'fluid_cell_housing',
    'chamber': 'item_cell_housing',
    'pipe': 'item_cell_housing',
    'frame': 'item_cell_housing',
    'crucible': 'fluid_cell_housing',
    'module': 'basic_card',
    'component': 'basic_card',
    'filter': 'blank_pattern',
    'gauge': 'cell_component_1k',
    'meter': 'cell_component_1k',
    'lamp': 'paint_ball',
    'book': 'guide',
    'rail': 'tool_base',
    'arm': 'tool_base',
    'target': 'tool_base',
    'tweezers': 'tool_base',
    'carrier': 'tool_base',
    'pod': 'tool_base',
    'upgrade': 'card_speed',
    'upgrade_creative': 'card_speed',
}


def ae2_icon(name):
    if name not in _AE2_ICONS:
        with zipfile.ZipFile(AE2_JAR) as jar:
            raw = jar.read(f'assets/ae2/textures/item/{name}.png')
        img = Image.open(io.BytesIO(raw)).convert('RGBA')
        if img.size != (16, 16):
            img = img.resize((16, 16), Image.NEAREST)
        _AE2_ICONS[name] = img
    return _AE2_ICONS[name].copy()


def recolor_icon(base, color, accent):
    """Keeps AE2's shading, swaps the hue to the item colour and lifts highlights."""
    th, ts, tv = colorsys.rgb_to_hsv(*[c / 255 for c in rgba(color)[:3]])
    ah, asat, av = colorsys.rgb_to_hsv(*[c / 255 for c in rgba(accent)[:3]])
    out = Image.new('RGBA', base.size, (0, 0, 0, 0))
    src = base.load()
    dst = out.load()
    for y in range(base.size[1]):
        for x in range(base.size[0]):
            r, g, b, a = src[x, y]
            if a == 0:
                continue
            _, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            ns = min(1.0, 0.18 + 1.05 * ts * (0.45 + 0.75 * s))
            nv = min(1.0, 0.06 + 0.86 * v)
            nr, ng, nb = colorsys.hsv_to_rgb(th, ns, nv)
            if v > 0.90:
                # specular pixel: keep a hint of the item accent colour
                ar, ag, ab = colorsys.hsv_to_rgb(ah, min(1.0, 0.35 + asat * 0.6), min(1.0, 0.62 + av * 0.3))
                nr, ng, nb = (nr * 0.45 + ar * 0.55, ng * 0.45 + ag * 0.55, nb * 0.45 + ab * 0.55)
            dst[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
    return out


def item_texture_certus(d):
    """Dropped raw mineral icon: the AE2 certus quartz crystal cluster silhouette, recolored
    along a dark->crystal->highlight ramp in the mineral's own colour; transparent kept."""
    src = Image.open(CERTUS_TPL).convert('RGBA')
    out = new_img()
    spx, opx = src.load(), out.load()
    cry = rgba(d['color'])[:3]
    hi = rgba(d['accent'])[:3]
    dark = _tint(cry, -0.55)
    spots = [(x, y) for y in range(16) for x in range(16) if spx[x, y][3] > 20]
    ls = [sum(spx[x, y][:3]) / 3 for x, y in spots]
    lo, hiL = (min(ls), max(ls)) if ls else (0, 1)
    for x, y in spots:
        r, g, b = spx[x, y][:3]
        L = (r + g + b) / 3
        t = (L - lo) / (hiL - lo) if hiL > lo else 0.5
        if t < 0.5:
            c = _lerp(dark, cry, t / 0.5)
        else:
            c = _lerp(cry, hi, (t - 0.5) / 0.5)
        opx[x, y] = (c[0], c[1], c[2], 255)
    return out


def item_texture_tool(d):
    """Vanilla diamond tool silhouette, kept pixel-for-pixel; only the metal head is
    recoloured along the crystal ramp, the wooden handle keeps its vanilla colour."""
    src = Image.open(TOOL_TPL_DIR / f"{d['tool_type']}.png").convert('RGBA')
    out = new_img()
    spx, opx = src.load(), out.load()
    cry = rgba(d['color'])[:3]
    hi = rgba(d['accent'])[:3]
    dark = _tint(cry, -0.55)
    spots = [(x, y) for y in range(16) for x in range(16) if spx[x, y][3] > 20]
    ls = [sum(spx[x, y][:3]) / 3 for x, y in spots]
    lo, hiL = (min(ls), max(ls)) if ls else (0, 1)
    for x, y in spots:
        r, g, b, a = spx[x, y]
        if r > g:
            opx[x, y] = (r, g, b, a)  # wooden handle, unchanged
            continue
        L = (r + g + b) / 3
        t = (L - lo) / (hiL - lo) if hiL > lo else 0.5
        c = _lerp(dark, cry, t / 0.5) if t < 0.5 else _lerp(cry, hi, (t - 0.5) / 0.5)
        opx[x, y] = (c[0], c[1], c[2], 255)
    return out


def item_texture_ae2(d):
    kind = d['kind']
    if d.get('special') == 'ore_drop':
        return item_texture_certus(d)
    if kind == 'bucket':
        img = new_img()
        draw_bucket(img, '#c2ccd6', '#f3f8fc', sum(ord(c) for c in d['id']), FLUIDS[d['fluid']]['color'])
        return img
    base = ae2_icon(KIND_BASE.get(kind, 'item_cell_housing'))
    img = recolor_icon(base, d['color'], d['accent'])
    if kind in ('board', 'pcb', 'die', 'module'):
        acc = rgba(d['accent'])
        level = d.get('level', 1)
        # contact pads along the bottom edge
        for i in range(3):
            x = 4 + i * 3
            if img.getpixel((x, 13))[3] > 0 or True:
                img.putpixel((x, 13), acc)
        if kind == 'board':
            for i in range(level):
                img.putpixel((13, 3 + i * 2), (255, 214, 92, 255))
    if kind in ('upgrade', 'upgrade_creative'):
        acc = rgba(d['accent'])
        # glowing core + contact pins so the module reads as a slotted card
        for (x, y) in [(7, 6), (8, 6), (7, 7), (8, 7)]:
            if img.getpixel((x, y))[3] > 0:
                img.putpixel((x, y), (255, 255, 255, 255))
        for (x, y) in [(6, 5), (9, 5), (6, 8), (9, 8)]:
            if img.getpixel((x, y))[3] > 0:
                img.putpixel((x, y), (acc[0], acc[1], acc[2], 255))
        if d['id'] == 'upgrade_creative':
            for (x, y) in [(5, 4), (10, 4), (12, 7), (3, 9)]:
                if img.getpixel((x, y))[3] > 0:
                    img.putpixel((x, y), (255, 236, 160, 255))
    if kind == 'wafer':
        acc = rgba(d['accent'])
        for (x, y) in [(5, 5), (10, 5), (5, 10), (10, 10)]:
            if img.getpixel((x, y))[3] > 0:
                img.putpixel((x, y), (acc[0], acc[1], acc[2], 120))
    return img


def item_texture(d):
    img = new_img()
    seed = sum(ord(c) for c in d['id'])
    kind = d['kind']
    if kind == 'bucket':
        fc = FLUIDS[d['fluid']]['color']
        draw_bucket(img, '#c2ccd6', '#f3f8fc', seed, fc)
    elif kind == 'board':
        draw_board(img, d['color'], d['accent'], seed, d.get('family'), d.get('level', 1))
    elif kind in KIND_FUNCS:
        KIND_FUNCS[kind](img, d['color'], d['accent'], seed)
    else:
        draw_generic_module(img, d['color'], d['accent'], seed)
    return img


# ---------------------------------------------------------------------------
# Fluid textures
# ---------------------------------------------------------------------------

def fluid_textures(f):
    rnd = random.Random(sum(ord(c) for c in f['id']) + 17)
    col = f['color']
    rgba_col = rgba(col)
    # still
    still = Image.new('RGBA', (16, 16), rgba_col)
    for _ in range(26):
        x, y = rnd.randint(0, 15), rnd.randint(0, 15)
        c = shade(col, rnd.uniform(-0.18, 0.22))
        P(still, x, y, c)
        if rnd.random() < 0.5:
            P(still, (x + 1) % 16, y, shade(col, rnd.uniform(-0.12, 0.16)))
    for y in range(0, 16, 4):
        start = rnd.randint(0, 15)
        for i in range(4):
            P(still, (start + i) % 16, (y + (i // 2)) % 16, shade(col, 0.28))
    # flowing
    flowing = Image.new('RGBA', (16, 16), rgba_col)
    for x in range(16):
        phase = (x * 5 + rnd.randint(0, 3)) % 16
        for y in range(16):
            val = (math.sin((y + phase) / 16 * math.tau) + 1) / 2
            P(flowing, x, y, shade(col, -0.18 + 0.42 * val))
    return still, flowing


# ---------------------------------------------------------------------------
# Block textures and models
# ---------------------------------------------------------------------------

MACHINE_DEFS = {
    'chemical_synthesizer': ('#4f9c9a', '#ffd36a'),
    'photolithography_machine': ('#6a66c9', '#9d7bff'),
    'duv_photolithography_machine': ('#485ed0', '#66d9ff'),
    'euv_photolithography_machine': ('#7a45b8', '#ff7bf0'),
}


def metal_base(img, base='#5d6a7c', accent='#7d8ca0'):
    rnd = random.Random(sum(ord(c) for c in base))
    rect(img, 0, 0, 15, 15, base)
    rect(img, 0, 0, 15, 1, shade(base, 0.2))
    rect(img, 0, 14, 15, 15, shade(base, -0.25))
    rect(img, 0, 0, 1, 15, shade(base, 0.1))
    rect(img, 14, 0, 15, 15, shade(base, -0.2))
    for x in range(2, 14, 4):
        for y in range(2, 14, 4):
            P(img, x, y, accent)
    line(img, 3, 8, 12, 8, shade(base, -0.12))
    line(img, 8, 3, 8, 12, shade(base, -0.12))


def machine_front(img, base, accent, lit=False):
    metal_base(img, '#4f5d70', '#8697ab')
    # dark window
    rect(img, 2, 3, 13, 12, '#151b28')
    border(img, 2, 3, 13, 12, shade(accent, -0.45))
    if lit:
        rect(img, 4, 5, 11, 10, shade(accent, -0.1))
        rect(img, 5, 6, 8, 7, shade(accent, 0.5))
        # light rays
        for x in range(4, 12, 2):
            P(img, x, 11, shade(accent, 0.35))
        P(img, 11, 5, '#ffffff')
    else:
        rect(img, 4, 5, 11, 10, '#25314a')
        line(img, 5, 9, 10, 6, shade(accent, -0.25))
    # status lights
    for i, x in enumerate((3, 5, 11, 13)):
        P(img, x, 2, accent if i < 2 else '#31435d')
    # vents
    for y in (4, 6, 8, 10):
        line(img, 1, y, 1, y + 1, '#2b3545')
        line(img, 14, y, 14, y + 1, '#2b3545')


def make_block_textures():
    import block_assets as BA
    BA.generate(ASSETS, C.BLOCKS, NS)

    # liquid block models/blockstates
    for fid in FLUIDS:
        model = {'textures': {'particle': f'{NS}:block/{fid}_still'}}
        (ASSETS / f'models/block/{fid}.json').write_text(json.dumps(model, indent=2))
        (ASSETS / f'blockstates/{fid}.json').write_text(json.dumps({'variants': {'': {'model': f'{NS}:block/{fid}'}}}, indent=2))


# ---------------------------------------------------------------------------
# Write generated files
# ---------------------------------------------------------------------------

def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


UPGRADE_LANG = [
    ('upgrade_overclock', '超频模块：处理时间减半，耗电翻倍（最多 2 张）',
     'Overclock Module: halves processing time, doubles energy use (max 2)'),
    ('upgrade_parallel', '并行模块：同时处理多份配方（最多 3 张）',
     'Parallel Module: processes several sets at once (max 3)'),
    ('upgrade_efficiency', '节能模块：耗电 -40%/张（最多 3 张）',
     'Efficiency Module: -40% energy per card (max 3)'),
    ('upgrade_fluid_saver', '节流模块：流体消耗 -25%/张（最多 2 张）',
     'Fluid Saver Module: -25% fluid per card (max 2)'),
    ('upgrade_capacity', '扩容模块：流体与能量容量翻倍（最多 2 张）',
     'Capacity Module: doubles fluid and energy buffers (max 2)'),
    ('upgrade_fortune', '富集模块：25%/张 概率额外多产出一份',
     'Yield Module: +25% chance per card of one extra output'),
    ('upgrade_creative', '创造升级：装上后立即完成且不耗电',
     'Creative Upgrade: instant completion, no energy cost'),
]

GUI_LANG = [
    ('gui.ae2lithography.side.off', '关闭', 'Off'),
    ('gui.ae2lithography.side.input', '输入', 'Input'),
    ('gui.ae2lithography.side.output', '输出', 'Output'),
    ('gui.ae2lithography.side.both', '双向', 'Both'),
    ('gui.ae2lithography.side.hint', '左键切换该面模式', 'Click to cycle this face'),
    ('gui.ae2lithography.face.down', '下', 'D'),
    ('gui.ae2lithography.face.up', '上', 'U'),
    ('gui.ae2lithography.face.north', '北', 'N'),
    ('gui.ae2lithography.face.south', '南', 'S'),
    ('gui.ae2lithography.face.west', '西', 'W'),
    ('gui.ae2lithography.face.east', '东', 'E'),
    ('gui.ae2lithography.energy', '内部能量', 'Internal Energy'),
    ('port.ae2lithography.item_input', '物品输入口', 'Item Input Port'),
    ('port.ae2lithography.fluid_input', '流体输入口', 'Fluid Input Port'),
    ('port.ae2lithography.energy_input', '能量输入口', 'Energy Input Port'),
    ('port.ae2lithography.output', '成品输出口', 'Product Output Port'),
    ('message.ae2lithography.structure.controller', '控制器', 'controller'),
    ('gui.ae2lithography.tank.empty', '空', 'Empty'),
    ('gui.ae2lithography.config.tab', '配置', 'Config'),
    ('gui.ae2lithography.config.back', '返回', 'Back'),
    ('gui.ae2lithography.config.title', '物品配置', 'Item Configuration'),
    ('gui.ae2lithography.config.hint', '左键点击方块面循环切换', 'Click a face to cycle its mode'),
    ('gui.ae2lithography.config.eject', '弹出：%s', 'Eject: %s'),
    ('gui.ae2lithography.config.eject.on', '开', 'On'),
    ('gui.ae2lithography.config.eject.off', '关', 'Off'),
    ('gui.ae2lithography.config.eject.name', '自动弹出', 'Auto Eject'),
    ('gui.ae2lithography.config.eject.hint', '开启后每 20 刻把产物推入相邻容器/储罐', 'Pushes products into neighbours every 20 ticks'),
]

# Ore block: clean dimension base (stone / deepslate / netherrack / end stone) with the
# spot layout borrowed from a vanilla ore template; only the spot pixels are recolored to
# the crystal ramp. The certus crystal cluster is used only for the dropped raw item icon.
ORE_DEFS = {
    'lithonite_ore': dict(base='stone', spot='iron_ore', crystal='#8a6cf0', hi='#e6dcff', seed=11),
    'deepslate_lithonite_ore': dict(base='deepslate', spot='deepslate_diamond_ore', crystal='#8a6cf0', hi='#e6dcff', seed=23),
    'nether_lithonite_ore': dict(base='netherrack', spot='iron_ore', crystal='#f07a3c', hi='#ffd8a8', seed=37),
    'abyssal_lithonite_ore': dict(base='deepslate', spot='deepslate_diamond_ore', crystal='#3fd0e0', hi='#d6f6ff', seed=41),
    'ender_lithonite_ore': dict(base='end_stone', spot='diamond_ore', crystal='#b07ce8', hi='#f0e6ff', seed=53),
}

ORE_TPL_DIR = Path(__file__).resolve().parent / 'ore_templates'
CERTUS_TPL = ORE_TPL_DIR / 'certus_crystal.png'
TOOL_TPL_DIR = ORE_TPL_DIR / 'tools'


def _tint(rgb, f):
    r, g, b = rgb
    if f >= 0:
        r, g, b = [int(c + (255 - c) * f) for c in (r, g, b)]
    else:
        r, g, b = [int(c * (1 + f)) for c in (r, g, b)]
    return (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))


def _lerp(a, b, t):
    return tuple(int(aa + (bb - aa) * t) for aa, bb in zip(a, b))


def draw_ore(odef):
    """Clean dimension base block, with the spot layout borrowed from a vanilla ore template.
    Base pixels are kept byte-for-byte; only spot pixels are recolored along a
    dark->crystal->highlight ramp using the spot template's own luminance."""
    im = Image.open(ORE_TPL_DIR / f"{odef['base']}.png").convert('RGB')
    spot = Image.open(ORE_TPL_DIR / f"{odef['spot']}.png").convert('RGB')
    spx, px = spot.load(), im.load()
    cry_rgb = rgba(odef['crystal'])[:3]
    hi_rgb = rgba(odef['hi'])[:3]
    dark_rgb = _tint(cry_rgb, -0.55)
    spots = [(x, y) for y in range(16) for x in range(16)
             if max(*spx[x, y]) - min(*spx[x, y]) > 14]
    ls = [sum(spx[x, y][:3]) / 3 for x, y in spots]
    lo, hiL = (min(ls), max(ls)) if ls else (0, 1)
    for x, y in spots:
        r, g, b = spx[x, y]
        L = (r + g + b) / 3
        t = (L - lo) / (hiL - lo) if hiL > lo else 0.5
        if t < 0.5:
            c = _lerp(dark_rgb, cry_rgb, t / 0.5)
        else:
            c = _lerp(cry_rgb, hi_rgb, (t - 0.5) / 0.5)
        px[x, y] = c
    return im.convert('RGBA')


def generate_ore_assets():
    tex = ASSETS / 'textures/block'
    mod = ASSETS / 'models/block'
    sta = ASSETS / 'blockstates'
    tex.mkdir(parents=True, exist_ok=True)
    mod.mkdir(parents=True, exist_ok=True)
    sta.mkdir(parents=True, exist_ok=True)
    for bid, odef in ORE_DEFS.items():
        draw_ore(odef).save(tex / f'{bid}.png')
        write_json(mod / f'{bid}.json',
                   {'parent': 'minecraft:block/cube_all', 'textures': {'all': f'{NS}:block/{bid}'}})
        write_json(sta / f'{bid}.json',
                   {'variants': {'': {'model': f'{NS}:block/{bid}'}}})


def generate_assets():
    # remove stale generated files in case of renames
    for sub in ('recipes', 'recipe'):
        old = DATA / sub
        if old.exists():
            import shutil
            shutil.rmtree(old)

    lang_zh = {}
    lang_en = {}
    lang_zh['itemGroup.ae2lithography'] = 'AE2 光刻工艺'
    lang_en['itemGroup.ae2lithography'] = 'AE2 Lithography'

    for iid, d in ITEMS.items():
        if d.get('special') == 'tool':
            img = item_texture_tool(d)
        elif d.get('special') == 'creative_element':
            img = item_texture(d)
        else:
            img = item_texture_ae2(d)
        img.save(ASSETS / f'textures/item/{iid}.png')
        write_json(ASSETS / f'models/item/{iid}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/{iid}'}})
        lang_zh[f'item.{NS}.{iid}'] = d['zh']
        lang_en[f'item.{NS}.{iid}'] = d['en']

    # block items
    block_names = {bid: (b['zh'], b['en']) for bid, b in C.BLOCKS.items()}
    for bid, (zh, en) in block_names.items():
        lang_zh[f'block.{NS}.{bid}'] = zh
        lang_en[f'block.{NS}.{bid}'] = en
        write_json(ASSETS / f'models/item/{bid}.json', {'parent': f'{NS}:block/{bid}'})

    for fid, f in FLUIDS.items():
        still, flowing = fluid_textures(f)
        still.save(ASSETS / f'textures/block/{fid}_still.png')
        flowing.save(ASSETS / f'textures/block/{fid}_flowing.png')
        lang_zh[f'fluid_type.{NS}.{fid}'] = f['zh']
        lang_en[f'fluid_type.{NS}.{fid}'] = f['en']
        lang_zh[f'fluid.{NS}.{fid}'] = f['zh']
        lang_en[f'fluid.{NS}.{fid}'] = f['en']
        lang_zh[f'block.{NS}.{fid}'] = f['zh']
        lang_en[f'block.{NS}.{fid}'] = f['en']

    # family name keys
    for fam, zh, en, _c, _targets in FAMILIES:
        lang_zh[f'board.{NS}.{fam}'] = zh
        lang_en[f'board.{NS}.{fam}'] = en

    for key, zh, en in TOOLTIP_TRANSLATIONS:
        lang_zh[key] = zh
        lang_en[key] = en

    # one JEI page per process station
    lang_zh['jei.ae2lithography.station.litho'] = '光刻机（图形转移）'
    lang_en['jei.ae2lithography.station.litho'] = 'Lithography (Pattern Transfer)'
    for sid, st in C.STATIONS.items():
        lang_zh[f'jei.ae2lithography.station.{sid}'] = st['zh']
        lang_en[f'jei.ae2lithography.station.{sid}'] = st['en']

    for uid, zh, en in UPGRADE_LANG:
        lang_zh[f'tooltip.ae2lithography.{uid}'] = zh
        lang_en[f'tooltip.ae2lithography.{uid}'] = en
    for key, zh, en in GUI_LANG:
        lang_zh[key] = zh
        lang_en[key] = en

    write_json(ASSETS / 'lang/zh_cn.json', lang_zh)
    write_json(ASSETS / 'lang/en_us.json', lang_en)

    make_block_textures()

    # Loot tables for all placeable blocks + pickaxe mineable tag
    block_ids = list(block_names.keys())
    ORE_DROP = {
        'lithonite_ore': 'raw_lithonite',
        'deepslate_lithonite_ore': 'raw_lithonite',
        'nether_lithonite_ore': 'raw_inferno_lithonite',
        'abyssal_lithonite_ore': 'raw_abyssal_lithonite',
        'ender_lithonite_ore': 'raw_ender_lithonite',
    }
    # drop loot tables left over from blocks that no longer exist
    for stale in (DATA / 'loot_table/blocks').glob('*.json'):
        if stale.stem not in block_names:
            stale.unlink()
    for bid in block_ids:
        if bid in ORE_DROP:
            raw = ORE_DROP[bid]
            silk_entry = {
                'type': 'minecraft:item',
                'conditions': [{
                    'condition': 'minecraft:match_tool',
                    'predicate': {
                        'predicates': {
                            'minecraft:enchantments': [
                                {'enchantments': 'minecraft:silk_touch', 'levels': {'min': 1}}
                            ]
                        }
                    }
                }],
                'name': f'{NS}:{bid}'
            }
            normal_entry = {
                'type': 'minecraft:item',
                'functions': [
                    {'function': 'minecraft:apply_bonus', 'enchantment': 'minecraft:fortune',
                     'formula': 'minecraft:ore_drops'},
                    {'function': 'minecraft:explosion_decay'}
                ],
                'name': f'{NS}:{raw}'
            }
            write_json(DATA / 'loot_table/blocks' / f'{bid}.json', {
                'type': 'minecraft:block',
                'pools': [{
                    'bonus_rolls': 0.0,
                    'rolls': 1.0,
                    'entries': [{
                        'type': 'minecraft:alternatives',
                        'children': [silk_entry, normal_entry]
                    }]
                }]
            })
            continue
        write_json(DATA / 'loot_table/blocks' / f'{bid}.json', {
            'type': 'minecraft:block',
            'pools': [{
                'rolls': 1,
                'entries': [{'type': 'minecraft:item', 'name': f'{NS}:{bid}'}],
                'conditions': [{'condition': 'minecraft:survives_explosion'}]
            }]
        })
    write_json(ROOT / 'src/main/resources/data/minecraft/tags/block/mineable/pickaxe.json',
               {'replace': False, 'values': [f'{NS}:{bid}' for bid in block_ids]})
    write_json(ROOT / 'src/main/resources/data/minecraft/tags/block/needs_netherite_tool.json',
               {'replace': False, 'values': [f'{NS}:{bid}' for bid in ORE_DROP]})

    # Ore blocks: cube_all model + blockstate + ore texture (not the machine cabinet generator)
    generate_ore_assets()

    for path, data in RECIPES.items():
        write_json(DATA / 'recipe' / path, data)

    # Disable AE2's own inscriber recipes for the four processor chain items; they are
    # produced only on this mod's lithography line. The same recipe RL is overwritten with
    # an empty recipe so the original AE2 inscriber recipe no longer registers.
    DISABLE_AE2_RECIPES = [
        'inscriber/silicon_print',
        'inscriber/logic_processor',
        'inscriber/calculation_processor',
        'inscriber/engineering_processor',
    ]
    ae2_recipe_dir = ROOT / 'src/main/resources/data/ae2/recipe'
    for rel in DISABLE_AE2_RECIPES:
        write_json(ae2_recipe_dir / f'{rel}.json', {'type': 'minecraft:empty'})


TOOLTIP_TRANSLATIONS = [
    ('tooltip.ae2lithography.manual', '右键打开光刻工艺图册，查看全部光刻与化学品合成配方。', 'Right-click to open the lithography recipe book.'),
    ('tooltip.ae2lithography.calibrator', '右键 AE2 机器查看光刻升级；右键本模组设备查看运行状态。', 'Right-click an AE2 machine to inspect its lithography upgrade, or our machines to inspect status.'),
    ('tooltip.ae2lithography.board.targets', '适用机器：%s', 'Applicable machines: %s'),
    ('tooltip.ae2lithography.board.energy', '装机后 AE 能耗：×%s', 'Installed AE energy cost: x%s'),
    ('tooltip.ae2lithography.board.install', '手持该主板右键对应的 AE2 机器即可安装。', 'Right-click a matching AE2 machine while holding this board to install it.'),
    ('tooltip.ae2lithography.upgrade_i', '一级升级：AE 能耗降低 25%', 'Mk.I: -25% AE energy use'),
    ('tooltip.ae2lithography.upgrade_ii', '二级升级：AE 能耗降低 40%', 'Mk.II: -40% AE energy use'),
    ('tooltip.ae2lithography.upgrade_iii', '三级升级：AE 能耗降低 55%', 'Mk.III: -55% AE energy use'),
    ('board.ae2lithography.installed', '已安装：%s', 'Installed: %s'),
    ('board.ae2lithography.wrong_target', '目标机器不匹配：%s 主板只能安装到对应 AE2 机器。', 'Wrong machine: this board cannot be installed here.'),
    ('board.ae2lithography.too_low', '该机器已安装同级或更高级的光刻升级。', 'This machine already has an equal or higher tier upgrade.'),
    ('board.ae2lithography.upgraded', '已安装 %s，AE 能耗降至 ×%s。', 'Installed %s. AE energy use is now x%s.'),
    ('board.ae2lithography.none', '该机器尚未安装光刻升级。', 'This machine has no lithography upgrade.'),
    ('message.ae2lithography.upgrade.info', '光刻升级：%s（AE 能耗 ×%s）', 'Lithography upgrade: %s (AE energy x%s)'),
    ('message.ae2lithography.target.none', '这里没有可校准的 AE2 机器或光刻设备。', 'Nothing to calibrate here.'),
    ('message.ae2lithography.status.header', '=== %s ===', '=== %s ==='),
    ('message.ae2lithography.status.kind.lithography', '设备类型：光刻机（等级 %s）', 'Machine: Photolithography (tier %s)'),
    ('message.ae2lithography.status.kind.chemical', '设备类型：化学品合成机（等级 %s）', 'Machine: Chemical Synthesizer (tier %s)'),
    ('message.ae2lithography.status.energy', '能量：%s / %s FE', 'Energy: %s / %s FE'),
    ('message.ae2lithography.status.idle', '状态：待机（放入原料并通入流体与 FE 后自动开始）', 'Status: Idle (insert items, fluids and FE to start)'),
    ('message.ae2lithography.status.active', '状态：正在加工 %s（%s / %s 刻）', 'Status: Running %s (%s / %s ticks)'),
    ('message.ae2lithography.status.inputs', '输入槽：%s', 'Input slots: %s'),
    ('message.ae2lithography.status.tanks', '输入流体：%s', 'Input fluids: %s'),
    ('message.ae2lithography.status.output_tank', '输出流体：%s', 'Output fluid: %s'),
    ('message.ae2lithography.status.output_slot', '产物槽：%s', 'Output slot: %s'),
    ('message.ae2lithography.status.empty', '空', 'empty'),
    ('message.ae2lithography.status.fluid', '%s（%s mB）', '%s (%s mB)'),
    ('message.ae2lithography.manual_hint', '提示：右键控制器可查看状态；空手潜行右键取出全部物品；结构搭建完成后接口方块才会导通。', 'Tip: right-click the controller for status; sneak-right-click with an empty hand to pull items; ports only work once the multiblock is assembled.'),
    ('message.ae2lithography.status.formed', '结构：已成型（多方块搭建完成）', 'Structure: formed'),
    ('message.ae2lithography.status.unformed', '结构：未成型（右键查看缺失方块）', 'Structure: incomplete (right-click for missing blocks)'),
    ('message.ae2lithography.structure.incomplete', '多方块结构未完成：需要 %s 个方块，当前缺少 %s 个。', 'Multiblock incomplete: %s blocks required, %s missing.'),
    ('message.ae2lithography.structure.missing', ' - 缺少 %2$s @ (%1$s)', ' - missing %2$s at (%1$s)'),
    ('message.ae2lithography.structure.more', ' - ……还有更多缺失方块', ' - ...and more'),
    ('message.ae2lithography.structure.help', '提示：控制器所在的正面决定整机朝向。底层正面中间是晶圆装载口，其上方是控制器；左右为能量输入口与化学品注入口，背面是成品输出口，顶层中央安装光学塔。',
     'Tip: the controller front sets the machine orientation. The wafer load port sits at the front bottom centre with the controller above it; energy and chemical inlets are on the sides, the product outlet at the back, and the optical stack on the top centre.'),
    ('message.ae2lithography.use_ports', '控制器不接受直接输入：请使用晶圆装载口、化学品注入口、能量输入口与成品输出口。',
     'The controller takes no direct input. Use the wafer load port, chemical inlet, energy inlet and product outlet.'),
    ('message.ae2lithography.port.full', '装载口输入槽已满或该物品无法用于当前设备。', 'The load port input slots are full or this item is not used by the machine.'),
    ('message.ae2lithography.port.needs_fluid', '请手持装有流体的容器或流体管道对注入口使用。', 'Use a filled fluid container or a fluid pipe on this inlet.'),
    ('message.ae2lithography.port.energy', '能量输入口：%s / %s FE', 'Energy inlet: %s / %s FE'),
    ('message.ae2lithography.port.unlinked', '该接口尚未连接到已成型的光刻设备。', 'This port is not linked to an assembled machine.'),
    ('message.ae2lithography.port.linked', '接口已连接：%s。可用管道/漏斗自动化。', 'Port linked: %s. Pipes and hoppers work here.'),
    ('message.ae2lithography.no_recipe', '没有匹配的配方：检查物品数量、流体种类与设备等级。', 'No matching recipe: check item counts, fluids and machine tier.'),
    ('screen.ae2lithography.title', '光刻工艺图册', 'Lithography Recipe Book'),
    ('screen.ae2lithography.page', '第 %s / %s 页', 'Page %s / %s'),
    ('screen.ae2lithography.hint', '滚轮或点击下方按钮翻页 · Esc 关闭', 'Scroll or click the buttons below · Esc to close'),
    ('screen.ae2lithography.lithography', '光刻工艺 · %s 台', 'Lithography · Tier %s'),
    ('screen.ae2lithography.chemical', '化学品合成', 'Chemical Synthesis'),
    ('screen.ae2lithography.time', '%s 刻', '%s ticks'),
    ('screen.ae2lithography.energy', '%s FE', '%s FE'),
    ('screen.ae2lithography.items', '物品', 'Items'),
    ('screen.ae2lithography.fluids', '流体', 'Fluids'),
    ('screen.ae2lithography.amount', '%s mB', '%s mB'),
    ('screen.ae2lithography.count', '×%s', 'x%s'),
    ('screen.ae2lithography.empty', '没有可显示的配方', 'No recipes to show'),
    ('screen.ae2lithography.prev', '上一页', 'Previous'),
    ('screen.ae2lithography.next', '下一页', 'Next'),
    ('screen.ae2lithography.close', '关闭', 'Close'),
    ('screen.ae2lithography.tier_short', 'T%s', 'T%s'),
    ('jei.ae2lithography.lithography', '光刻机', 'Lithography Machine'),
    ('jei.ae2lithography.lithography.tier', '需要光刻机：T%s', 'Requires Photolithography Tier %s'),
    ('jei.ae2lithography.lithography.info', '%s 刻 · %s FE', '%s ticks · %s FE'),
    ('jei.ae2lithography.station.tier', '需要工艺站等级：T%s', 'Requires station tier %s'),
    ('tooltip.ae2lithography.station.body', '单方块工艺站：放入材料与流体、通入 FE 即可运行本工序的全部配方。',
     'Single-block process bench: insert items and fluids, feed FE, and it runs every recipe of this step.'),
    ('message.ae2lithography.status.kind.station', '设备类型：工艺站（等级 %s）', 'Machine: Process Station (tier %s)'),
    ('message.ae2lithography.status.bench', '工艺站：%s', 'Station: %s'),
    ('message.ae2lithography.bench.ready', '该设备是独立工艺站：放下即用，无需搭建多方块结构。',
     'This is a standalone bench: place it and it works, no multiblock needed.'),
    ('jei.ae2lithography.chemical', '化学品合成机', 'Chemical Synthesizer'),
    ('jei.ae2lithography.label.machine', '机器', 'Machine'),
    ('jei.ae2lithography.label.items', '材料', 'Items'),
    ('jei.ae2lithography.label.fluids', '流体', 'Fluids'),
    ('jei.ae2lithography.label.output', '产物', 'Output'),
    ('jei.ae2lithography.chemical.info', '%s 刻 · %s FE', '%s ticks · %s FE'),
    ('tooltip.ae2lithography.cpu.core', '光刻合成核心：合成任务主控', 'Lithography Crafting Core: job controller'),
    ('tooltip.ae2lithography.cpu.parallel', '并行处理阵列：协处理单元', 'Parallel Processing Array: co-processing unit'),
    ('tooltip.ae2lithography.cpu.memory', '合成存储阵列：合成缓存', 'Crafting Memory Array: job storage'),
    ('tooltip.ae2lithography.cpu.monitor', '工艺监视器：显示当前合成任务', 'Process Monitor: shows the running job'),
    ('tooltip.ae2lithography.cpu.threads', '并行线程：%s', 'Parallel threads: %s'),
    ('tooltip.ae2lithography.cpu.storage', '合成存储：%s 字节', 'Crafting storage: %s bytes'),
    ('tooltip.ae2lithography.cpu.speed', '核心加速：×%s', 'Core speed: x%s'),
    ('tooltip.ae2lithography.cpu.build', '可单独搭成合成 CPU，也可与 AE2 合成单元混用', 'Builds a standalone crafting CPU; mixes with AE2 crafting units'),
    ('jei.ae2lithography.cpu.info',
     '搭建：把方块摆成完整长方体（例如 3×2×1），接入 ME 网络通电后成形。\n'
     '光刻合成核心：任务主控，提供 ×2 / ×3 / ×4 全局加速。\n'
     '并行处理阵列：每块 10 / 13 / 16 条协处理线程（AE2 原生为 1）。\n'
     '合成存储阵列：每块 4M / 16M / 64M 字节合成缓存。\n'
     '工艺监视器：显示当前任务与进度。',
     'Build: place the blocks as a solid cuboid (for example 3x2x1) and power it from an ME network.\n'
     'Crafting Core: job controller, adds a x2 / x3 / x4 global speed multiplier.\n'
     'Parallel Array: 10 / 13 / 16 co-processing threads per block (AE2 vanilla is 1).\n'
     'Memory Array: 4M / 16M / 64M bytes of job storage per block.\n'
     'Process Monitor: shows the running job and progress.'),
    ('message.ae2lithography.autobuild.success', '自动搭建完成：%s，放置 %s 个方块', 'Auto-built %s: placed %s blocks'),
    ('message.ae2lithography.autobuild.creative', '自动搭建完成：%s，放置 %s 个方块（创造模式不消耗）', 'Auto-built %s: placed %s blocks (creative, free)'),
    ('message.ae2lithography.autobuild.complete', '%s 已经搭好了', '%s is already complete'),
    ('message.ae2lithography.autobuild.missing', '材料不足，还缺：%s', 'Not enough materials, missing: %s'),
    ('message.ae2lithography.autobuild.blocked', '自动搭建失败：%s 处位置被占用（首个 %s）', 'Auto-build blocked: %s positions are occupied (first %s)'),
    ('screen.ae2lithography.objective.title', '终极目标：创造元件', 'Ultimate Goal: Creative Element'),
    ('screen.ae2lithography.objective.body',
     '本模组的终极目标：合成【创造元件】。\n'
     '\n'
     '合成路线：\n'
     '1. 开采四种稀有晶石矿；粗矿经破碎→精矿→精炼→构件进入产线。\n'
     '2. 硅料拉长成晶圆，经光刻制成各类裸片与电路板。\n'
     '3. 为 15 类 AE2 机器升级主板 Mk.I → Mk.II → Mk.III。\n'
     '4. 搭建光刻合成核心、并行处理阵列、合成存储阵列，逐级升到 Mk.III。\n'
     '5. 集齐六种模块合成【创造升级】。\n'
     '6. 在 T3 光刻机上，用全部 Mk.III 主板 + 创造升级 + 并行/存储 Mk.III 合成创造元件。',
     'The ultimate goal of this mod: craft the Creative Element.\n'
     '\n'
     'Progression:\n'
     '1. Mine the four rare crystal ores; raw ore goes through crushing -> concentrate -> refining -> components.\n'
     '2. Grow silicon into wafers, then lithograph them into dies and circuit boards.\n'
     '3. Upgrade boards for the 15 AE2 machine families from Mk.I to Mk.II to Mk.III.\n'
     '4. Build the crafting core, parallel array and memory array, upgrading each to Mk.III.\n'
     '5. Combine the six modules into the Creative Upgrade.\n'
     '6. On the tier-3 lithography machine, fuse every Mk.III board + Creative Upgrade + Mk.III parallel and memory arrays into the Creative Element.'),
    ('screen.ae2lithography.cpu_intro.title', '光刻合成 CPU', 'Lithography Crafting CPU'),
    ('screen.ae2lithography.cpu_intro.body',
     'AE2 合成 CPU 的独立上位方块，自成一整套，可单独搭建。\n'
     '\n'
     '搭建：摆成完整长方体（如 3×2×1、3×3×1），接入 ME 网络通电即成形；缺角或 L 形不成形，和 AE2 规则一致。\n'
     '\n'
     '光刻合成核心 Mk.I/II/III：存储 64K/256K/1M 字节，基础线程 4/8/12，全局加速 ×2/×3/×4。\n'
     '并行处理阵列 Mk.I/II/III：每块 10/13/16 条协处理线程（AE2 原生每块 1 条）。\n'
     '合成存储阵列 Mk.I/II/III：每块 4M/16M/64M 字节合成缓存。\n'
     '工艺监视器：显示当前任务与进度。\n'
     '\n'
     '加速倍率只作用于含光刻核心的 CPU，原生 AE2 CPU 数值不变。\n'
     'Mk.II / Mk.III 可用低一级方块 + 材料在光刻机上升级，无需拆机重建。',
     'A standalone upper tier replacement for the AE2 crafting CPU, built from its own blocks.\n'
     '\n'
     'Build: place them as a solid cuboid (3x2x1, 3x3x1, ...) and power it from an ME network.\n'
     'Missing corners or L shapes do not form, same rule as AE2.\n'
     '\n'
     'Crafting Core Mk.I/II/III: 64K/256K/1M bytes, 4/8/12 base threads, x2/x3/x4 global speed.\n'
     'Parallel Array Mk.I/II/III: 10/13/16 co-processing threads per block (AE2 vanilla is 1).\n'
     'Memory Array Mk.I/II/III: 4M/16M/64M bytes of job storage per block.\n'
     'Process Monitor: shows the running job and progress.\n'
     '\n'
     'The speed multiplier only applies to CPUs that contain a lithography core;\n'
     'vanilla AE2 CPUs keep their native numbers.\n'
     'Mk.II / Mk.III can be upgraded in the lithography machine from the lower tier block.')
]

# Java registries -----------------------------------------------------------------

def gen_items_java():
    lines = []
    lines.append('package com.ae2lithography.registry;\n')
    lines.append('import java.util.Collections;\nimport java.util.LinkedHashMap;\nimport java.util.Map;\n')
    lines.append('import com.ae2lithography.AE2Lithography;\nimport com.ae2lithography.item.BoardFamily;\nimport com.ae2lithography.item.BoardItem;\nimport com.ae2lithography.item.CalibratorItem;\nimport com.ae2lithography.item.GuideBookItem;\nimport com.ae2lithography.item.LithoniteTier;\nimport com.ae2lithography.item.UpgradeModuleItem;\n')
    lines.append('import net.minecraft.world.item.Item;\nimport net.minecraft.world.item.ItemStack;\nimport net.minecraft.world.item.Rarity;\n')
    lines.append('import net.minecraft.world.item.AxeItem;\nimport net.minecraft.world.item.HoeItem;\nimport net.minecraft.world.item.PickaxeItem;\nimport net.minecraft.world.item.ShovelItem;\nimport net.minecraft.world.item.SwordItem;\n')
    lines.append('import net.neoforged.bus.api.IEventBus;\nimport net.neoforged.neoforge.registries.DeferredItem;\nimport net.neoforged.neoforge.registries.DeferredRegister;\n')
    lines.append('public final class ModItems {')
    lines.append('    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(AE2Lithography.MODID);')
    lines.append('    public static final Map<String, DeferredItem<? extends Item>> ALL = new LinkedHashMap<>();\n')
    # special names mapping
    for iid, d in ITEMS.items():
        const = iid.upper()
        if iid == 'lithography_manual':
            expr = 'register("lithography_manual", () -> new GuideBookItem(new Item.Properties().stacksTo(1).rarity(Rarity.UNCOMMON)))'
            typ = 'DeferredItem<GuideBookItem>'
        elif iid == 'litho_multimeter':
            expr = 'register("litho_multimeter", () -> new CalibratorItem(new Item.Properties().stacksTo(1)))'
            typ = 'DeferredItem<CalibratorItem>'
        elif d['special'] == 'board':
            fam = d['family'].upper()
            lvl = d['level']
            expr = f'registerBoard("{iid}", BoardFamily.{fam}, {lvl})'
            typ = 'DeferredItem<BoardItem>'
        elif d['special'] == 'tool':
            tcls = {'pickaxe': 'PickaxeItem', 'axe': 'AxeItem', 'shovel': 'ShovelItem',
                    'hoe': 'HoeItem', 'sword': 'SwordItem'}[d['tool_type']]
            expr = (f'register("{iid}", () -> new {tcls}(LithoniteTier.INSTANCE, '
                    'new Item.Properties().stacksTo(1)))')
            typ = f'DeferredItem<{tcls}>'
        elif d['special'] == 'creative_element':
            expr = ('register("creative_element", () -> new Item(new Item.Properties()'
                    '.stacksTo(1).rarity(Rarity.EPIC)))')
            typ = 'DeferredItem<Item>'
        elif d['special'] == 'bucket':
            continue
        elif d['kind'] in ('upgrade', 'upgrade_creative'):
            expr = ('register(\"%s\", () -> new UpgradeModuleItem('
                    'new Item.Properties().stacksTo(1), \"tooltip.ae2lithography.%s\"))') % (iid, iid)
            typ = 'DeferredItem<UpgradeModuleItem>'
        else:
            expr = f'register("{iid}", () -> new Item(new Item.Properties()))'
            typ = 'DeferredItem<Item>'
        lines.append(f'    public static final {typ} {const} = {expr};')
    lines.append('')
    lines.append('    private ModItems() {}')
    lines.append('')
    lines.append('    private static <T extends Item> DeferredItem<T> register(String name, java.util.function.Supplier<T> supplier) {')
    lines.append('        DeferredItem<T> item = ITEMS.register(name, supplier);')
    lines.append('        ALL.put(name, item);')
    lines.append('        return item;')
    lines.append('    }')
    lines.append('')
    lines.append('    private static DeferredItem<BoardItem> registerBoard(String name, BoardFamily family, int level) {')
    lines.append('        DeferredItem<BoardItem> item = ITEMS.register(name, () -> new BoardItem(new Item.Properties().stacksTo(16), family, level));')
    lines.append('        ALL.put(name, item);')
    lines.append('        return item;')
    lines.append('    }')
    lines.append('')
    lines.append('    public static void register(IEventBus bus) {')
    lines.append('        ITEMS.register(bus);')
    lines.append('    }')
    lines.append('')
    lines.append('    public static ItemStack stack(String name, int count) {')
    lines.append('        DeferredItem<? extends Item> holder = ALL.get(name);')
    lines.append('        if (holder == null) {')
    lines.append('            holder = ALL.values().stream().filter(h -> h.getId().getPath().equals(name)).findFirst().orElse(null);')
    lines.append('        }')
    lines.append('        return holder == null ? ItemStack.EMPTY : new ItemStack(holder.get(), count);')
    lines.append('    }')
    lines.append('')
    lines.append('    public static Map<String, DeferredItem<? extends Item>> all() { return Collections.unmodifiableMap(ALL); }')
    lines.append('}')
    (JAVA / 'registry/ModItems.java').write_text('\n'.join(lines) + '\n')



def gen_structures_java():
    """Writes the multiblock layouts defined in define_content.STRUCTURES as Java."""
    lines = []
    lines.append('package com.ae2lithography.multiblock;\n')
    lines.append('import com.ae2lithography.block.MachineKind;')
    lines.append('import com.ae2lithography.registry.ModBlocks;')
    lines.append('')
    lines.append('/** Generated from tools/define_content.py - do not edit by hand. */')
    lines.append('final class GeneratedStructures {')
    lines.append('    private GeneratedStructures() {}')
    lines.append('')
    lines.append('    static void install() {')
    for mid, st in C.STRUCTURES.items():
        ctrl = mid.upper()
        lines.append(f'        MultiblockStructure.register("{mid}", MachineKind.{st["kind"]}, {st["tier"]},')
        lines.append(f'                ModBlocks.{ctrl}.get(), new MultiblockStructure.Cell[]{{')
        cells = sorted(st['cells'].items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][0]))
        for (x, y, z), part in cells:
            if (x, y, z) == st['controller']:
                lines.append(f'                        new MultiblockStructure.Cell({x}, {y}, {z}, null),')
            else:
                lines.append(f'                        new MultiblockStructure.Cell({x}, {y}, {z}, StructurePart.{C.PART_ENUM[part]}),')
        lines.append('                });')
    lines.append('    }')
    lines.append('}')
    (JAVA / 'multiblock/GeneratedStructures.java').write_text('\n'.join(lines) + '\n')

    write_machine_station()


def gen_fluids_java():
    lines = []
    lines.append('package com.ae2lithography.registry;\n')
    lines.append('import java.util.Collections;\nimport java.util.LinkedHashMap;\nimport java.util.Map;\n')
    lines.append('import com.ae2lithography.AE2Lithography;\n')
    lines.append('import net.minecraft.core.BlockPos;\nimport net.minecraft.core.registries.Registries;\nimport net.minecraft.world.item.Item;\nimport net.minecraft.world.item.Items;\nimport net.minecraft.world.level.BlockGetter;\nimport net.minecraft.world.level.block.Block;\nimport net.minecraft.world.level.block.LiquidBlock;\nimport net.minecraft.world.level.block.state.BlockBehaviour;\nimport net.minecraft.world.level.block.state.BlockState;\nimport net.minecraft.world.level.material.Fluid;\nimport net.minecraft.world.level.material.FluidState;\nimport net.minecraft.world.level.material.MapColor;\nimport net.minecraft.world.level.material.PushReaction;\nimport net.neoforged.bus.api.IEventBus;\nimport net.neoforged.neoforge.fluids.BaseFlowingFluid;\nimport net.neoforged.neoforge.fluids.FluidType;\nimport net.neoforged.neoforge.registries.DeferredBlock;\nimport net.neoforged.neoforge.registries.DeferredHolder;\nimport net.neoforged.neoforge.registries.DeferredItem;\nimport net.neoforged.neoforge.registries.DeferredRegister;\nimport net.neoforged.neoforge.registries.NeoForgeRegistries;\n')
    lines.append('public final class ModFluids {')
    lines.append('    public static final DeferredRegister<FluidType> FLUID_TYPES = DeferredRegister.create(NeoForgeRegistries.Keys.FLUID_TYPES, AE2Lithography.MODID);')
    lines.append('    public static final DeferredRegister<Fluid> FLUIDS = DeferredRegister.create(Registries.FLUID, AE2Lithography.MODID);')
    lines.append('    public static final DeferredRegister.Blocks FLUID_BLOCKS = DeferredRegister.createBlocks(AE2Lithography.MODID);')
    lines.append('    public static final Map<String, Entry> ALL = new LinkedHashMap<>();\n')
    for fid, f in FLUIDS.items():
        args = f'"{fid}", 0x{f["color"].lstrip("#")}, {f["density"]}, {f["viscosity"]}, {f["light"]}'
        lines.append(f'    public static final Entry {fid.upper()} = make({args});')
    lines.append('')
    lines.append('    private ModFluids() {}')
    lines.append('')
    lines.append('    private static Entry make(String id, int color, int density, int viscosity, int light) {')
    lines.append('        Entry entry = new Entry(id, color, density, viscosity, light);')
    lines.append('        ALL.put(id, entry);')
    lines.append('        return entry;')
    lines.append('    }')
    lines.append('')
    lines.append('    public static void register(IEventBus bus) {')
    lines.append('        ALL.values().forEach(Entry::register);')
    lines.append('        FLUID_TYPES.register(bus);')
    lines.append('        FLUIDS.register(bus);')
    lines.append('        FLUID_BLOCKS.register(bus);')
    lines.append('    }')
    lines.append('')
    lines.append('    public static Map<String, Entry> all() { return Collections.unmodifiableMap(ALL); }')
    lines.append('    public static Entry byId(String id) { return ALL.get(id); }')
    lines.append('')
    lines.append('    public static final class Entry {')
    lines.append('        public final String id;')
    lines.append('        public final int color;')
    lines.append('        public final int density;')
    lines.append('        public final int viscosity;')
    lines.append('        public final int light;')
    lines.append('        public DeferredHolder<FluidType, FluidType> type;')
    lines.append('        public DeferredHolder<Fluid, BaseFlowingFluid.Source> still;')
    lines.append('        public DeferredHolder<Fluid, BaseFlowingFluid.Flowing> flowing;')
    lines.append('        public DeferredBlock<LiquidBlock> block;')
    lines.append('        public DeferredItem<Item> bucket;')
    lines.append('        public BaseFlowingFluid.Properties properties;')
    lines.append('')
    lines.append('        private Entry(String id, int color, int density, int viscosity, int light) {')
    lines.append('            this.id = id;')
    lines.append('            this.color = color;')
    lines.append('            this.density = density;')
    lines.append('            this.viscosity = viscosity;')
    lines.append('            this.light = light;')
    lines.append('        }')
    lines.append('')
    lines.append('        private void register() {')
    lines.append('            ALL.put(id, this);')
    lines.append('            type = FLUID_TYPES.register(id, () -> new FluidType(FluidType.Properties.create()')
    lines.append('                    .density(density).viscosity(viscosity).temperature(300).lightLevel(light)));')
    lines.append('            bucket = ModItems.ITEMS.register(id + "_bucket", () -> new net.minecraft.world.item.BucketItem(still.get(),')
    lines.append('                    new Item.Properties().craftRemainder(Items.BUCKET).stacksTo(1)));')
    lines.append('            ModItems.ALL.put(id + "_bucket", bucket);')
    lines.append('            block = FLUID_BLOCKS.register(id, () -> new LiquidBlock(still.get(),')
    lines.append('                    BlockBehaviour.Properties.of().mapColor(MapColor.WATER).replaceable().noCollission()')
    lines.append('                            .strength(100.0F).pushReaction(PushReaction.DESTROY).noLootTable().liquid()')
    lines.append('                            .sound(net.minecraft.world.level.block.SoundType.EMPTY)) {')
    lines.append('                @Override public int getLightEmission(BlockState state, BlockGetter level, BlockPos pos) { return light; }')
    lines.append('            });')
    lines.append('            still = FLUIDS.register(id, () -> new BaseFlowingFluid.Source(properties));')
    lines.append('            flowing = FLUIDS.register(id + "_flowing", () -> new BaseFlowingFluid.Flowing(properties));')
    lines.append('            properties = new BaseFlowingFluid.Properties(type::get, still::get, flowing::get)')
    lines.append('                    .block(block).bucket(bucket).slopeFindDistance(2).levelDecreasePerBlock(1).tickRate(5);')
    lines.append('        }')
    lines.append('    }')
    lines.append('}')
    (JAVA / 'registry/ModFluids.java').write_text('\n'.join(lines) + '\n')


def write_machine_station():
    """Keeps the MachineStation enum in lockstep with the station list."""
    lines = ['package com.ae2lithography.block;', '',
             '/**',
             ' * One bench of the wafer line. Every lithography recipe names exactly one',
             ' * station, and a machine only ever runs the recipes that belong to its own',
             ' * station, so the flow is spread over dedicated machines instead of a single',
             ' * do-everything box.',
             ' */',
             'public enum MachineStation {',
             '    /** Pattern transfer inside the big lithography machines (I-LINE / DUV / EUV). */',
             '    LITHO("litho"),']
    body = ['    ' + sid.upper() + '("' + sid + '"),' for sid in C.STATIONS]
    body[-1] = body[-1].rstrip(',') + ';'
    lines += body
    lines += ['',
              '    private final String id;',
              '',
              '    MachineStation(String id) {',
              '        this.id = id;',
              '    }',
              '',
              '    /** Recipe field and lang key; identical to the block id of the bench. */',
              '    public String id() {',
              '        return id;',
              '    }',
              '',
              '    public boolean matches(String station) {',
              '        return id.equals(station);',
              '    }',
              '',
              '    public static MachineStation byId(String id) {',
              '        for (MachineStation station : values()) {',
              '            if (station.id.equals(id)) {',
              '                return station;',
              '            }',
              '        }',
              '        return LITHO;',
              '    }',
              '}']
    (JAVA / 'block/MachineStation.java').write_text('\n'.join(lines) + '\n')


def main():
    generate_assets()
    gen_items_java()
    gen_fluids_java()
    gen_structures_java()
    # docs recipe book
    write_docs()
    print('Generated assets, recipes, docs and Java registries.')


def fmt_stack(s):
    return f'{s["count"]}× {display_name(s["item"])}'


AE2_ZH = {}
try:
    import zipfile as _zf
    _jar = Path('.research/ae2.jar')
    if _jar.exists():
        _z = _zf.ZipFile(_jar)
        for _lang in ('assets/ae2/lang/zh_cn.json', 'assets/ae2/lang/en_us.json'):
            try:
                _data = json.loads(_z.read(_lang).decode('utf-8'))
            except KeyError:
                continue
            for _k, _v in _data.items():
                if _k.startswith('item.ae2.'):
                    AE2_ZH.setdefault(_k[len('item.ae2.'):], _v)
                elif _k.startswith('block.ae2.'):
                    AE2_ZH.setdefault(_k[len('block.ae2.'):], _v)
            if AE2_ZH:
                break
except Exception:
    AE2_ZH = {}

VANILLA_ZH = {
    'bone_meal': '骨粉', 'book': '书', 'charcoal': '木炭', 'clay_ball': '黏土球', 'coal': '煤炭',
    'comparator': '红石比较器', 'copper_ingot': '铜锭', 'diamond': '钻石', 'glass': '玻璃',
    'glowstone': '荧石', 'glowstone_dust': '荧石粉', 'gold_ingot': '金锭', 'gold_nugget': '金粒',
    'honeycomb': '蜜脾', 'ice': '冰', 'iron_ingot': '铁锭', 'iron_nugget': '铁粒',
    'lapis_lazuli': '青金石', 'piston': '活塞', 'redstone': '红石', 'redstone_block': '红石块',
    'sand': '沙子', 'string': '线', 'white_wool': '白色羊毛', 'water': '水',
    'cobblestone': '圆石', 'cobbled_deepslate': '深板岩圆石', 'tuff': '凝灰岩', 'andesite': '安山岩',
    'amethyst_shard': '紫水晶碎片', 'kelp': '海带', 'netherite_scrap': '下界合金碎片',
    'nether_star': '下界之星', 'end_crystal': '末影水晶',
    'obsidian': '黑曜石', 'crying_obsidian': '哭泣的黑曜石', 'amethyst_block': '紫水晶块',
    'quartz_block': '石英块', 'lapis_block': '青金石块', 'terracotta': '陶瓦',
    'prismarine_shard': '海晶石碎片', 'prismarine_crystals': '海晶砂粒', 'sea_lantern': '海晶灯',
    'slime_ball': '黏液球', 'emerald': '绿宝石', 'quartz': '下界石英', 'soul_sand': '灵魂沙',
    'blaze_rod': '烈焰棒', 'blaze_powder': '烈焰粉', 'magma_cream': '岩浆膏', 'ghast_tear': '恶魂之泪',
    'nether_wart': '下界疣', 'netherite_ingot': '下界合金锭', 'ender_pearl': '末影珍珠',
    'ender_eye': '末影之眼', 'dragon_breath': '龙息', 'echo_shard': '回响碎片', 'end_stone': '末地石',
    'chorus_fruit': '紫颂果', 'breeze_rod': '微风棒', 'wind_charge': '风弹', 'diamond_block': '钻石块',
}


def display_name(ref, lang_zh=None):
    if ref.startswith('#'):
        if ref == '#minecraft:leaves':
            return '任意树叶（#minecraft:leaves）'
        return ref
    if ref.startswith('ae2lithography:'):
        path = ref.split(':', 1)[1]
        if path in C.ITEMS:
            return C.ITEMS[path]['zh']
        if path in C.BLOCKS:
            return C.BLOCKS[path]['zh']
        return path
    if ref.startswith('ae2:'):
        key = ref.split(':', 1)[1]
        return AE2_ZH.get(key, key.replace('_', ' '))
    key = ref.split(':', 1)[1]
    return VANILLA_ZH.get(key, key.replace('_', ' '))


def fmt_fluid(fid):
    if fid == 'minecraft:water':
        return '水'
    return C.FLUIDS[fid.split(':', 1)[1]]['zh']


def write_docs():
    block_items = len(C.BLOCKS)
    lines = ['# AE2 光刻工艺 —— 机器结构与配方总览（自动生成）', '',
             f'共 {len(ITEMS) + block_items} 个物品（{len(ITEMS)} 个常规物品含 30 个流体桶 + {block_items} 个方块物品）、'
             f'{len(FLUIDS)} 种流体、{len(RECIPES)} 条配方。', '',
             '## 流程速览', '',
             '- 在工作台制作 `精密花岗岩机架`、`光刻机外壳`、`洁净室外壳`（纯白外壳）、`光刻观察窗` 与四种接口方块；这些方块既能单独合成，也直接参与控制器配方。',
             '- 用外壳 / 观察窗 / 光学平台 / 接口 / 光学件搭起 5×4×3 的 `超纯化学品合成机`：正面是控制器与观察窗，腔体内部是光学平台与反应腔。',
             '- 用化学品合成机把水、钢瓶与化学原料加工成 30 种超纯流体。',
             '- 搭 5×4×3 的 `光刻机`（T1），用多物品 + 多流体配方制作晶圆、PCB 与 Mk.I 主板。',
             '- 用光刻机先造出 `准分子激光模块` 与 `DUV 投影镜筒`，再搭 7×4×3 的 `深紫外光刻机`（T2）。',
             '- 用 DUV 先造出三种 EUV 光学方块，再搭 7×4×3 的 `极紫外光刻机`（T3），产出 Mk.III 主板。',
             '- 手持主板右键对应 AE2 机器完成升级，AE 能耗降至 25% / 40% / 55%。', '',
             '## 多方块结构', '']
    for mid, st in C.STRUCTURES.items():
        name = C.BLOCKS[mid]['zh'] if mid in C.BLOCKS else mid
        counts = {}
        for part in st['cells'].values():
            if part is None:
                continue
            counts[part] = counts.get(part, 0) + 1
        layout = '、'.join(f'{C.BLOCKS[k]["zh"]} ×{v}' for k, v in sorted(counts.items(), key=lambda kv: -kv[1]))
        lines.append(f'- **{name}**：{st["length"]} × {st["height"]} × {st["depth"]}，共 {len(st["cells"])} 个方块 —— {layout}')
    lines += ['', '## 工序机器（单方块，免组装）', '',
              '104 条光刻配方按工序拆到 11 台单方块机器上，另有一台多方块光刻机 `光刻机（图形转移）` 负责图形转移。每台机器只接受属于自己工序的配方，正面即可接漏斗、流体管道与 Mekanism 储罐。', '']
    counts = {}
    for r in RECIPES.values():
        if r['type'] == f'{NS}:lithography':
            counts[r['station']] = counts.get(r['station'], 0) + 1
    for sid, st in C.STATIONS.items():
        n = counts.get(sid, 0)
        if n == 0:
            continue
        lines.append(f'- **{st["zh"]}**（`{sid}`）：{n} 条配方')
    lines += ['', '接口方块固定为四种：`晶圆装载口`（物品输入）、`化学品注入口`（流体输入）、`能量输入口`（FE 输入）、`成品输出口`（物品/流体输出）。',
              '控制器本体不提供任何自动化接口，所有输入输出必须经由这四个接口方块。', '',
              '## 光刻与合成配方', '']
    for path, r in RECIPES.items():
        if r['type'].startswith('minecraft:'):
            continue
        if r['type'] == f'{NS}:lithography':
            res = f'{r["result"]["count"]}× {display_name(r["result"]["item"])}（T{r["tier"]} / {r["processing_time"]} 刻 / {r["energy"]} FE）'
            sid = r.get('station') or 'litho'
            head = C.STATIONS[sid]['zh'] if sid in C.STATIONS else '光刻'
        else:
            res = f'{r["result"]["amount"]} mB {fmt_fluid(r["result"]["fluid"])}（{r["processing_time"]} 刻 / {r["energy"]} FE）'
            head = '化学品合成'
        merged = {}
        for st in r['ingredients']:
            merged[st['item']] = merged.get(st['item'], 0) + st.get('count', 1)
        items = ' + '.join(f'{cnt}× {display_name(iid)}' for iid, cnt in merged.items())
        fluids = ' + '.join(f'{fmt_fluid(f["fluid"])} {f["amount"]} mB' for f in r['fluids'])
        lines.append(f'- **{res}** ← {head}：{items}' + (f' ｜ 流体：{fluids}' if fluids else ''))
    lines.append('')
    lines.append('## 工作台配方')
    lines.append('')
    lines.append('### 有序合成（工作台 3×3）')
    lines.append('')
    for path, r in RECIPES.items():
        if r['type'] != 'minecraft:crafting_shaped':
            continue
        out = r['result']
        name = display_name(out['id'])
        key = r.get('key', {})
        legend = '、'.join(f'`{sym}`={display_name(v["item"])}' for sym, v in key.items())
        pattern = ' / '.join(r['pattern'])
        lines.append(f'- **{out["count"]}× {name}** ← `{pattern}`　（{legend}）')
    lines.append('')
    lines.append('### 无序合成（工作台）')
    lines.append('')
    for path, r in RECIPES.items():
        if r['type'] != 'minecraft:crafting_shapeless':
            continue
        out = r['result']
        merged = {}
        for ing in r['ingredients']:
            key = ing['item'] if 'item' in ing else '#' + ing['tag']
            merged[key] = merged.get(key, 0) + ing.get('count', 1)
        items = ' + '.join(f'{cnt}× {display_name(iid)}' for iid, cnt in merged.items())
        lines.append(f'- **{out["count"]}× {display_name(out["id"])}** ← {items}')
    lines.append('')
    lines.append('## 全部物品清单')
    lines.append('')
    lines.append('| ID | 中文名 | 英文名 |')
    lines.append('|---|---|---|')
    for iid, d in ITEMS.items():
        lines.append(f'| `{iid}` | {d["zh"]} | {d["en"]} |')
    (DOCS / 'RECIPE_BOOK.md').write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()

# ---------------------------------------------------------------------------
# 1.13.0 GUI: language keys, fluid colour table and the machine screen texture
# ---------------------------------------------------------------------------

GUI_W, GUI_H = 200, 244


def _put(img, x, y, c):
    if 0 <= x < img.size[0] and 0 <= y < img.size[1]:
        img.putpixel((x, y), rgba(c) if isinstance(c, str) else c)


def _fill(img, x0, y0, x1, y1, c):
    for y in range(y0, y1):
        for x in range(x0, x1):
            _put(img, x, y, c)


def _frame(img, x0, y0, x1, y1, c):
    for x in range(x0, x1):
        _put(img, x, y0, c)
        _put(img, x, y1 - 1, c)
    for y in range(y0, y1):
        _put(img, x0, y, c)
        _put(img, x1 - 1, y, c)


def _panel(img, x, y, w, h, fill, border):
    _fill(img, x, y, x + w, y + h, fill)
    _frame(img, x, y, x + w, y + h, border)


def _slot(img, x, y):
    """18x18 recessed slot cavity in flat AE2 grey."""
    _fill(img, x - 1, y - 1, x + 17, y + 17, '#69707a')
    _fill(img, x, y, x + 16, y + 16, '#8f969f')
    _fill(img, x, y, x + 16, y + 1, '#6d747d')
    _fill(img, x, y, x + 1, y + 16, '#6d747d')
    _fill(img, x + 1, y + 16, x + 17, y + 17, '#d7dbe0')
    _fill(img, x + 16, y + 1, x + 17, y + 17, '#d7dbe0')


def _well(img, x0, y0, x1, y1):
    """Recessed dark trough for bars and readouts."""
    _fill(img, x0 - 1, y0 - 1, x1 + 1, y1 + 1, '#7b828b')
    _fill(img, x0, y0, x1, y1, '#4a5058')
    _fill(img, x0, y0, x1, y0 + 1, '#2f343a')
    _fill(img, x0, y0, x0 + 1, y1, '#2f343a')


def write_gui_texture():
    img = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    _fill(img, 0, 0, GUI_W, GUI_H, '#8d949c')
    _fill(img, 1, 1, GUI_W - 1, GUI_H - 1, '#c8ccd2')
    _fill(img, 1, 1, GUI_W - 1, 2, '#ffffff')
    _fill(img, 1, 1, 2, GUI_H - 1, '#ffffff')
    _fill(img, 1, GUI_H - 2, GUI_W - 1, GUI_H - 1, '#8d949c')
    _fill(img, GUI_W - 2, 1, GUI_W - 1, GUI_H - 1, '#8d949c')

    # title band
    _fill(img, 2, 2, GUI_W - 2, 22, '#b3b9c1')
    _fill(img, 2, 22, GUI_W - 2, 23, '#7b828b')
    _fill(img, 2, 2, GUI_W - 2, 3, '#d6dae0')

    # machine body plate
    _fill(img, 6, 24, 138, 110, '#c1c6cd')
    for row in range(5):
        for col in range(6):
            _slot(img, 16 + col * 20, 24 + row * 20)
    _slot(img, 150, 34)

    # arrow from the grid to the product slot
    _fill(img, 130, 39, 142, 43, '#8d949c')
    for step in range(4):
        _fill(img, 142, 39 - step, 143 + step, 43 + step, '#8d949c')

    # progress trough
    _well(img, 148, 56, 168, 60)
    # energy trough
    _well(img, 170, 24, 178, 76)
    # fluid troughs
    for i in range(7):
        x = 16 + i * 14
        _well(img, x, 114, x + 8, 146)
    # upgrade rail plate (right column)
    _fill(img, 144, 52, 166, 196, '#c1c6cd')
    for i in range(8):
        _slot(img, 150, 58 + i * 18)
    # player inventory plate
    _fill(img, 6, 152, 194, 240, '#c1c6cd')
    for row in range(3):
        for col in range(9):
            _slot(img, 16 + col * 18, 160 + row * 18)
    for col in range(9):
        _slot(img, 16 + col * 18, 222)

    # face switch recesses
    for i in range(6):
        y = 24 + i * 18
        _fill(img, 179, y - 1, 197, y + 17, '#7b828b')
        _fill(img, 180, y, 196, y + 16, '#4a5058')

    out = ASSETS / 'textures/gui/machine.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)


def write_fluid_colors():
    """Java-side colour table so the GUI can tint tanks without an atlas sprite lookup."""
    lines = [
        'package com.ae2lithography.client;',
        '',
        'import java.util.HashMap;',
        'import java.util.Map;',
        '',
        'import net.minecraft.world.level.material.Fluid;',
        '',
        '/** Flat colours used to draw fluids in the machine GUI. */',
        'public final class FluidColors {',
        '    private static final Map<Fluid, Integer> COLORS = new HashMap<>();',
        '',
        '    static {',
    ]
    for fid, f in C.FLUIDS.items():
        hexcol = f['color'].lstrip('#')
        lines.append(f"        register(\"{NS}:{fid}\", 0x{hexcol.upper()});")
    lines += [
        '    }',
        '',
        '    private FluidColors() {',
        '    }',
        '',
        '    private static void register(String id, int rgb) {',
        '        var fluid = net.minecraft.core.registries.BuiltInRegistries.FLUID.get(',
        '                net.minecraft.resources.ResourceLocation.parse(id));',
        '        COLORS.put(fluid, rgb);',
        '    }',
        '',
        '    public static int color(Fluid fluid) {',
        '        Integer rgb = COLORS.get(fluid);',
        '        return rgb == null ? 0x9FB4C8 : rgb;',
        '    }',
        '}',
    ]
    target = JAVA / 'client/FluidColors.java'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text('\n'.join(lines))


write_gui_texture()
write_fluid_colors()
