"""End-game item-network graph: dark starfield, central Creative Element,
grouped item icons radiating outward with colored links (reference-style)."""
import math, random
from PIL import Image, ImageDraw, ImageFont

random.seed(7)
W, H = 1600, 900
CX, CY = W / 2, 470
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
ITEM_DIR = "/home/user/Doubao/chats/38460803055949314/ae2-lithography/src/main/resources/assets/ae2lithography/textures/item/"

def font(p, s): return ImageFont.truetype(p, s)

GROUPS = [
    ("矿石精炼链", (255, 107, 138), "lithonite_component", [
        "raw_lithonite", "crushed_lithonite", "lithonite_concentrate", "lithonite_sulfate",
        "lithonite_crude", "refined_lithonite_ingot", "raw_abyssal_lithonite",
        "crushed_abyssal_lithonite", "refined_abyssal_ingot", "abyssal_component",
        "raw_ender_lithonite", "crushed_ender_lithonite", "refined_ender_ingot", "ender_component",
        "raw_inferno_lithonite", "inferno_lithonite_shard", "inferno_lithonite_alloy"]),
    ("晶圆制造", (63, 214, 232), "silicon_wafer", [
        "raw_silicon", "metallurgical_silicon", "polysilicon_chunk", "monocrystalline_silicon_ingot",
        "polished_silicon_wafer", "epitaxial_wafer", "oxidized_wafer", "nitride_wafer",
        "photoresist_wafer", "exposed_wafer", "developed_wafer", "etched_wafer", "doped_wafer",
        "annealed_wafer", "barrier_wafer", "copper_seed_wafer", "electroplated_wafer",
        "cmp_wafer", "test_wafer"]),
    ("光刻裸片", (138, 122, 255), "quantum_die", [
        "good_die", "logic_die", "memory_die", "photonic_die", "accelerator_die"]),
    ("主板家族", (245, 203, 92), "controller_board_mk3", [
        "drive_board_mk3", "crafting_board_mk3", "pattern_provider_board_mk3", "interface_board_mk3",
        "molecular_assembler_board_mk3", "inscriber_board_mk3", "charger_board_mk3", "energy_board_mk3",
        "io_port_board_mk3", "spatial_io_board_mk3", "wireless_board_mk3", "growth_accelerator_board_mk3",
        "condenser_board_mk3", "crystal_resonance_board_mk3"]),
    ("升级模块", (255, 143, 176), "upgrade_creative", [
        "upgrade_overclock", "upgrade_parallel", "upgrade_efficiency", "upgrade_fluid_saver",
        "upgrade_capacity", "upgrade_fortune"]),
    ("电路基板", (185, 139, 255), "hdi_pcb", [
        "single_sided_pcb", "double_sided_pcb", "ceramic_pcb", "base_circuit_board",
        "multilayer_pcb", "flexible_pcb", "silicon_interposer", "ic_substrate", "copper_clad_laminate"]),
    ("工具", (255, 168, 107), "lithonite_pickaxe", [
        "lithonite_axe", "lithonite_shovel", "lithonite_hoe", "lithonite_sword"]),
]

def load_icon(iid, size):
    try:
        im = Image.open(ITEM_DIR + iid + ".png").convert("RGBA")
        return im.resize((size, size), Image.NEAREST)
    except FileNotFoundError:
        return None

# Background: deep space gradient
img = Image.new("RGB", (W, H), (10, 14, 30))
d = ImageDraw.Draw(img, "RGBA")
for y in range(H):
    t = y / H
    r = int(10 + (20 - 10) * t); g = int(14 + (18 - 14) * t); b = int(30 + (44 - 30) * t)
    d.line([(0, y), (W, y)], fill=(r, g, b))

# Star field + diagonal streaks
for _ in range(320):
    x, y = random.randint(0, W), random.randint(0, H)
    d.point((x, y), fill=(255, 255, 255, random.randint(30, 120)))
for _ in range(14):
    x, y = random.randint(0, W), random.randint(0, H)
    d.line([(x, y), (x + 60, y - 30)], fill=(255, 255, 255, 18), width=1)

# Geometry: group cores on inner ring, leaves on outer ring
n = len(GROUPS)
R1, R2 = 150, 355
core_pos, leaf_pos = [], []
for gi, (name, color, core, leaves) in enumerate(GROUPS):
    ang = -math.pi / 2 + gi * 2 * math.pi / n
    cx = CX + R1 * math.cos(ang); cy = CY + R1 * math.sin(ang)
    core_pos.append((cx, cy, color, name))
    span = 2 * math.pi / n
    lp = []
    m = len(leaves)
    for li, lid in enumerate(leaves):
        a = ang + (li - (m - 1) / 2) * (span * 0.72 / max(m - 1, 1))
        r = R2 + random.uniform(-45, 45)
        lx = CX + r * math.cos(a); ly = CY + r * math.sin(a)
        lp.append((lx, ly, lid))
    leaf_pos.append(lp)

# Links layer (under icons)
link = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ld = ImageDraw.Draw(link)
# center glow behind core
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([CX - 90, CY - 90, CX + 90, CY + 90], fill=(255, 214, 107, 40))
link = Image.alpha_composite(link, glow)
ld = ImageDraw.Draw(link)

for (cx, cy, color, name), lp in zip(core_pos, leaf_pos):
    # center -> core
    ld.line([(CX, CY), (cx, cy)], fill=color + (200,), width=3)
    for (lx, ly, lid) in lp:
        ld.line([(cx, cy), (lx, ly)], fill=color + (90,), width=1)
    # neighbor leaves
    for i in range(len(lp) - 1):
        ld.line([(lp[i][0], lp[i][1]), (lp[i+1][0], lp[i+1][1])], fill=color + (40,), width=1)
img = Image.alpha_composite(img.convert("RGBA"), link).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")

def paste_icon(im, x, y, size):
    ic = load_icon(im, size)
    if ic is None: return
    img.paste(ic, (int(x - size / 2), int(y - size / 2)), ic)

# Central node: dark backing disc + gold ring so the pale crystal reads clearly
d.ellipse([CX - 52, CY - 52, CX + 52, CY + 52], fill=(18, 24, 42, 220), outline=(255, 214, 107, 230), width=3)
paste_icon("creative_element", CX, CY, 72)
d.text((CX, CY + 56), "创造元件", font=font(BOLD, 22), fill=(255, 214, 107), anchor="mm")

# Group cores + leaves
for gi, ((cx, cy, color, name), lp) in enumerate(zip(core_pos, leaf_pos)):
    paste_icon(GROUPS[gi][2], cx, cy, 42)
    d.text((cx, cy + 30), name, font=font(BOLD, 16), fill=color, anchor="mm")
    for (lx, ly, lid) in lp:
        paste_icon(lid, lx, ly, 28)

# Title
d.text((W / 2, 34), "AE2 光刻工艺 · 物品合成网络", font=font(BOLD, 28), fill=(232, 241, 255), anchor="mm")
d.text((W / 2, 70), "Creative Element Progression Network", font=font(REG, 15), fill=(159, 180, 212), anchor="mm")

out = "/home/user/Doubao/chats/38460803055949314/ae2-lithography/docs/recipe_network.png"
img.save(out)
print("saved", out, img.size)
