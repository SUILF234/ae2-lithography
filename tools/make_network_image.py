"""Progression network built from real recipe JSONs (graph.json).
Edges and nodes come from tools/build_graph.py; no hand-written item lists."""
import math, os, json, random
from PIL import Image, ImageDraw, ImageFont

ROOT = "/home/user/Doubao/chats/38460803055949314/ae2-lithography"
GRAPH = ROOT + "/tools/graph.json"
OUT = ROOT + "/docs/recipe_network.png"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

W, H = 1920, 1080
CX, CY = W / 2, 580

G = json.load(open(GRAPH, encoding="utf-8"))
NODES, EDGES, ROOT_KEY = G["nodes"], G["edges"], G["root"]

GROUP_ORDER = ["ore", "powder", "optics", "chem", "wafer", "die", "board", "cpu",
               "pcb", "machine", "tool", "upgrade", "vanilla", "ae2"]
GROUP_LABEL = {
    "ore": "矿石精炼", "powder": "粉末硅料", "optics": "光学掩膜", "chem": "化学品胶液",
    "wafer": "晶圆", "die": "裸片", "board": "主板", "cpu": "合成CPU", "pcb": "电路基板",
    "machine": "设备机器", "tool": "工具手册", "upgrade": "升级模块", "vanilla": "原版材料", "ae2": "AE2材料",
}
GROUP_COLOR = {
    "ore": (255, 107, 138), "powder": (210, 150, 90), "optics": (90, 200, 220),
    "chem": (170, 130, 255), "wafer": (63, 196, 210), "die": (138, 122, 255),
    "board": (245, 203, 92), "cpu": (120, 160, 255), "pcb": (185, 139, 255),
    "machine": (110, 224, 160), "tool": (230, 180, 110), "upgrade": (255, 143, 176),
    "vanilla": (150, 175, 200), "ae2": (120, 200, 200),
}

# blocks rendered as 3D cubes
BLOCKS = {
    "item:minecraft:obsidian", "item:minecraft:diamond_block", "item:minecraft:redstone_block",
    "item:minecraft:lapis_block", "item:minecraft:glass", "item:minecraft:andesite",
    "item:minecraft:tuff", "item:minecraft:cobblestone", "item:minecraft:cobbled_deepslate",
    "item:minecraft:terracotta", "item:minecraft:soul_sand", "item:minecraft:sand",
    "item:minecraft:sea_lantern", "item:minecraft:ice", "item:minecraft:amethyst_block",
    "item:minecraft:quartz_block", "item:minecraft:blackstone", "item:minecraft:crying_obsidian",
    "item:minecraft:end_stone", "item:minecraft:glowstone", "item:minecraft:white_wool",
    "item:ae2:quartz_glass",
}

def font(p, s): return ImageFont.truetype(p, s)

def _shade(tex, f):
    r, g, b, a = tex.split()
    m = lambda c: c.point(lambda v: min(255, int(v * f)))
    return Image.merge("RGBA", (m(r), m(g), m(b), a))

def cube(tex, S=18):
    tex = tex.resize((16, 16), Image.NEAREST)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    s = S * 0.6; cx = cy = S / 2
    top = [(cx, cy - s*0.55), (cx + s*0.8, cy - s*0.1), (cx, cy + s*0.35), (cx - s*0.8, cy - s*0.1)]
    left = [(cx - s*0.8, cy - s*0.1), (cx, cy + s*0.35), (cx, cy + s*1.2), (cx - s*0.8, cy + s*0.75)]
    right = [(cx + s*0.8, cy - s*0.1), (cx + s*0.8, cy + s*0.75), (cx, cy + s*1.2), (cx, cy + s*0.35)]
    def face(quad, f):
        xs = [p[0] for p in quad]; ys = [p[1] for p in quad]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        tw, th = max(1, int(round(x1-x0))), max(1, int(round(y1-y0)))
        t = _shade(tex, f).resize((tw, th), Image.NEAREST)
        mask = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(mask).polygon([(p[0]-x0, p[1]-y0) for p in quad], fill=255)
        img.paste(t, (int(round(x0)), int(round(y0))), mask)
    for q, f in [(right, 0.7), (left, 0.95), (top, 1.15)]: face(q, f)
    return img

def load_icon(key, size):
    v = NODES[key]
    tex = Image.open(v["tex"]).convert("RGBA")
    if key in BLOCKS:
        return cube(tex, size)
    return tex.resize((size, size), Image.NEAREST)

# group members
members = {g: [] for g in GROUP_ORDER}
for k, v in NODES.items():
    members[v["group"]].append(k)
for g in members:
    members[g].sort(key=lambda k: (NODES[k]["depth"] == -1, NODES[k]["depth"], k))

# ---- layout ----
R1 = 180
RING = [250, 278, 306, 334, 362, 390, 416, 440]
PARALLEL_RING = [436, 452, 466]
NG = len(GROUP_ORDER)

pos = {}  # key -> (x, y)
core_of = {}
# allocate angular span proportional to group size
total = sum(len(members[g]) for g in GROUP_ORDER)
cursor = -math.pi / 2
group_span = {}
for g in GROUP_ORDER:
    frac = len(members[g]) / total
    group_span[g] = frac * 2 * math.pi
    cursor += group_span[g]

cursor = -math.pi / 2
for g in GROUP_ORDER:
    ks = members[g]
    if not ks: continue
    span = group_span[g]
    a0 = cursor
    core = ks[0]
    core_of[g] = core
    pos[core] = (CX + R1 * math.cos(a0 + span/2), CY + R1 * math.sin(a0 + span/2))
    m = len(ks) - 1
    for li, k in enumerate(ks[1:], start=1):
        a = a0 + li * span / max(m, 1)
        d = NODES[k]["depth"]
        if d == -1:
            r = PARALLEL_RING[li % len(PARALLEL_RING)]
        else:
            r = RING[li % len(RING)]
        pos[k] = (CX + r * math.cos(a), CY + r * math.sin(a))
    cursor += span

# ---- background ----
img = Image.new("RGB", (W, H), (10, 14, 30))
d = ImageDraw.Draw(img, "RGBA")
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(10+10*t), int(14+4*t), int(30+14*t)))
random.seed(7)
for _ in range(360):
    d.point((random.randint(0, W), random.randint(0, H)),
            fill=(255, 255, 255, random.randint(30, 120)))

# ---- links ----
link = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ld = ImageDraw.Draw(link)
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([CX-95, CY-95, CX+95, CY+95], fill=(255, 214, 107, 40))
link = Image.alpha_composite(link, glow)
ld = ImageDraw.Draw(link)

# real edges: product -> input
for prod, ins in EDGES.items():
    if prod not in pos: continue
    x1, y1 = pos[prod]
    col = GROUP_COLOR[NODES[prod]["group"]]
    for i in ins:
        if i not in pos: continue
        x2, y2 = pos[i]
        ld.line([(x1, y1), (x2, y2)], fill=col + (14,), width=1)
# root main rays to depth-1 inputs
for i in EDGES.get(ROOT_KEY, []):
    if i in pos:
        ld.line([(CX, CY), pos[i]], fill=(255, 214, 107, 150), width=2)

img = Image.alpha_composite(img.convert("RGBA"), link).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")

def paste(key, x, y, size):
    ic = load_icon(key, size)
    d.ellipse([x-size*0.62, y-size*0.62, x+size*0.62, y+size*0.62], fill=(16, 23, 38, 200))
    img.paste(ic, (int(x-ic.width/2), int(y-ic.height/2)), ic)

# root
d.ellipse([CX-56, CY-56, CX+56, CY+56], fill=(18, 24, 42, 220), outline=(255, 214, 107, 230), width=3)
paste(ROOT_KEY, CX, CY, 74)
d.text((CX, CY+60), "创造元件", font=font(BOLD, 22), fill=(255, 214, 107), anchor="mm")

placed = []
for g in GROUP_ORDER:
    if g not in core_of: continue
    cx, cy = pos[core_of[g]]
    paste(core_of[g], cx, cy, 24)
    d.text((cx, cy+24), GROUP_LABEL[g], font=font(BOLD, 11), fill=GROUP_COLOR[g], anchor="mm")
    placed.append((cx, cy, 24, g))
    for k in members[g][1:]:
        x, y = pos[k]
        paste(k, x, y, 14)
        placed.append((x, y, 14, k))

# overlap audit
overlap = []
for i in range(len(placed)):
    x1, y1, s1, n1 = placed[i]
    for j in range(i+1, len(placed)):
        x2, y2, s2, n2 = placed[j]
        if math.hypot(x1-x2, y1-y2) < 13:
            overlap.append((n1, n2, round(math.hypot(x1-x2, y1-y2), 1)))

d.text((W/2, 36), "AE2 光刻工艺 · 物品合成网络", font=font(BOLD, 30), fill=(232, 241, 255), anchor="mm")
d.text((W/2, 74), "Creative Element Progression Network", font=font(REG, 16), fill=(159, 180, 212), anchor="mm")

img.save(OUT)
print("saved", OUT, img.size, "nodes:", len(pos), "edges:", sum(len(v) for v in EDGES.values()),
      "missing:", [k for k, v in NODES.items() if not v["tex_ok"]], "overlaps:", len(overlap))
if overlap[:12]: print("  sample:", overlap[:12])
