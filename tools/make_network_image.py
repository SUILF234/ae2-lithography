"""End-game item-network graph v4: finer groups, full vanilla+AE2 material ring,
isometric cube blocks. Real textures: mod item -> mod block front -> vanilla -> AE2 asset."""
import math, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
CX, CY = W / 2, 580
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
ROOT = "/home/user/Doubao/chats/38460803055949314/ae2-lithography"
ITEM_DIR = ROOT + "/src/main/resources/assets/ae2lithography/textures/item/"
BLOCK_DIR = ROOT + "/src/main/resources/assets/ae2lithography/textures/block/"
VAN_DIR = ROOT + "/tools/vanilla_assets/"
AE2_DIR = ROOT + "/tools/ae2_assets/"

def font(p, s): return ImageFont.truetype(p, s)

# ids rendered as 3D isometric cubes (blocks)
BLOCKS = {
    "mc:obsidian", "mc:diamond_block", "mc:redstone_block", "mc:lapis_block", "mc:glass",
    "mc:andesite", "mc:tuff", "mc:cobblestone", "mc:cobbled_deepslate", "mc:terracotta",
    "mc:soul_sand", "mc:sand", "mc:sea_lantern", "mc:ice", "mc:amethyst_block",
    "mc:quartz_block", "mc:blackstone", "mc:crying_obsidian", "mc:end_stone", "mc:glowstone",
    "mc:white_wool", "ae2:quartz_glass",
}

# (name, color, core_id, [leaf ids], outer?)  prefix mc: vanilla, ae2: AE2 asset
GROUPS = [
    ("主矿精炼", (255, 107, 138), "lithonite_component", [
        "raw_lithonite", "crushed_lithonite", "lithonite_concentrate", "lithonite_sulfate",
        "lithonite_crude", "refined_lithonite_ingot"], False),
    ("异星矿料", (230, 90, 160), "abyssal_component", [
        "raw_abyssal_lithonite", "crushed_abyssal_lithonite", "refined_abyssal_ingot",
        "abyssal_component", "raw_ender_lithonite", "crushed_ender_lithonite", "refined_ender_ingot",
        "ender_component", "raw_inferno_lithonite", "inferno_lithonite_shard", "inferno_lithonite_alloy"], False),
    ("金属粉末", (210, 150, 90), "copper_powder", [
        "cerium_oxide_powder", "cobalt_powder", "copper_powder", "gold_powder", "ruthenium_powder",
        "titanium_powder", "tungsten_powder"], False),
    ("硅粉耗材", (190, 160, 110), "silica_nanopowder", [
        "silica_nanopowder", "tin_droplet", "ultrapure_quartz_sand"], False),
    ("光学透镜", (90, 200, 220), "lens_element", [
        "fused_silica_glass", "quartz_lens_blank", "polished_lens", "lens_element",
        "quartz_crucible", "quartz_wafer_carrier"], False),
    ("掩膜镀膜", (70, 180, 200), "mask_blank", [
        "mask_blank", "mirror_coating", "euv_mask_blank", "reticle_pod"], False),
    ("胶树脂", (170, 130, 255), "photoresist_resin", [
        "organics", "photoresist_resin", "sensitizer_dye", "quencher_molecule", "photoacid_generator",
        "adhesion_promoter"], False),
    ("掺杂源", (150, 110, 230), "plasma_source", [
        "arsenic_source", "boron_source", "phosphorus_source", "gallium_source", "plasma_source",
        "euv_tin_source"], False),
    ("胶桶", (110, 175, 230), "developer_bucket", [
        "positive_photoresist_bucket", "negative_photoresist_bucket", "arf_photoresist_bucket",
        "euv_photoresist_bucket"], False),
    ("蚀刻清洗", (90, 160, 220), "cleaning_solution_bucket", [
        "buffered_hf_bucket", "cleaning_solution_bucket", "plasma_etchant_bucket", "solvent_stripper_bucket",
        "immersion_fluid_bucket", "supercritical_co2_bucket", "ultrapure_water_bucket"], False),
    ("抛光电镀", (120, 185, 210), "cmp_slurry_bucket", [
        "cmp_slurry_bucket", "copper_seed_solution_bucket", "dielectric_slurry_bucket",
        "electroplating_copper_bucket", "tungsten_slurry_bucket", "topcoat_polymer_bucket",
        "underlayer_coat_bucket", "euv_release_agent_bucket"], False),
    ("工艺气瓶", (150, 165, 190), "silane_cylinder", [
        "ammonia_cylinder", "fluorine_cylinder", "chlorine_cylinder", "argon_cylinder",
        "hydrogen_cylinder", "oxygen_cylinder", "nitrogen_cylinder"], False),
    ("气体桶", (140, 155, 180), "silane_gas_bucket", [
        "ammonia_gas_bucket", "hydrogen_gas_bucket", "oxygen_gas_bucket", "nitrogen_gas_bucket",
        "argon_purge_bucket", "tin_plasma_bucket"], False),
    ("拉晶", (63, 214, 200), "monocrystalline_silicon_ingot", [
        "raw_silicon", "metallurgical_silicon", "polysilicon_chunk", "monocrystalline_silicon_ingot",
        "polished_silicon_wafer", "epitaxial_wafer"], False),
    ("晶圆工序", (50, 195, 185), "silicon_wafer", [
        "oxidized_wafer", "nitride_wafer", "photoresist_wafer", "exposed_wafer", "developed_wafer",
        "etched_wafer", "doped_wafer", "annealed_wafer", "barrier_wafer", "copper_seed_wafer",
        "electroplated_wafer", "cmp_wafer", "test_wafer"], False),
    ("光刻裸片", (138, 122, 255), "quantum_die", [
        "good_die", "logic_die", "memory_die", "photonic_die", "accelerator_die"], False),
    ("主板核心", (245, 203, 92), "controller_board_mk3", [
        "drive_board_mk3", "crafting_board_mk3", "pattern_provider_board_mk3", "interface_board_mk3",
        "molecular_assembler_board_mk3", "inscriber_board_mk3", "charger_board_mk3", "energy_board_mk3"], False),
    ("主板扩展", (225, 180, 70), "io_port_board_mk3", [
        "spatial_io_board_mk3", "wireless_board_mk3", "growth_accelerator_board_mk3",
        "condenser_board_mk3", "crystal_resonance_board_mk3"], False),
    ("升级模块", (255, 143, 176), "upgrade_creative", [
        "upgrade_overclock", "upgrade_parallel", "upgrade_efficiency", "upgrade_fluid_saver",
        "upgrade_capacity", "upgrade_fortune"], False),
    ("电路板", (185, 139, 255), "base_circuit_board", [
        "single_sided_pcb", "double_sided_pcb", "ceramic_pcb", "base_circuit_board",
        "multilayer_pcb", "flexible_pcb"], False),
    ("封装基板", (165, 120, 240), "hdi_pcb", [
        "silicon_interposer", "ic_substrate", "copper_clad_laminate"], False),
    ("工艺站", (110, 224, 160), "photolithography_machine", [
        "duv_photolithography_machine", "euv_photolithography_machine", "cmp_polisher", "crystal_grower",
        "diffusion_furnace", "ion_implanter", "metrology_station", "plasma_etcher", "plating_bath",
        "spin_coater"], False),
    ("组装机", (95, 205, 140), "board_assembler", [
        "board_laminator", "board_sealer", "chemical_synthesizer", "pcb_line"], False),
    ("腔体泵", (150, 230, 120), "vacuum_chamber", [
        "turbomolecular_pump", "cryogenic_pump", "mass_flow_controller", "vacuum_gauge", "cleanroom_filter"], False),
    ("结构气路", (130, 215, 100), "precision_rail", [
        "vibration_isolator", "wafer_robot_arm", "wafer_tweezers", "precision_rail", "gas_manifold",
        "liquid_manifold", "temperature_controller", "rf_generator", "power_supply", "steel_frame",
        "wafer_stage", "mask_stage"], False),
    ("合成 CPU", (120, 160, 255), "lithography_cpu_monitor", [
        "lithography_cpu_core_mk3", "lithography_cpu_parallel_mk3", "lithography_cpu_memory_mk3"], False),
    ("工具手册", (230, 180, 110), "lithonite_pickaxe", [
        "lithonite_axe", "lithonite_shovel", "lithonite_hoe", "lithonite_sword",
        "litho_multimeter", "lithography_manual"], False),
    ("金属宝石", (150, 185, 215), "mc:iron_ingot", [
        "mc:copper_ingot", "mc:gold_ingot", "mc:iron_nugget", "mc:gold_nugget", "mc:raw_iron",
        "mc:raw_copper", "mc:raw_gold", "mc:diamond", "mc:emerald", "mc:netherite_ingot",
        "mc:netherite_scrap", "mc:quartz", "mc:lapis_lazuli", "mc:amethyst_shard", "mc:ender_pearl",
        "mc:echo_shard", "mc:ender_eye", "mc:ghast_tear"], True),
    ("矿物岩石", (140, 165, 150), "mc:cobblestone", [
        "mc:andesite", "mc:tuff", "mc:cobbled_deepslate", "mc:blackstone", "mc:obsidian",
        "mc:crying_obsidian", "mc:end_stone", "mc:sand", "mc:soul_sand", "mc:terracotta",
        "mc:white_wool", "mc:ice", "mc:sea_lantern", "mc:glowstone", "mc:amethyst_block",
        "mc:diamond_block", "mc:quartz_block", "mc:redstone_block", "mc:lapis_block", "mc:glass"], True),
    ("有机杂项", (190, 170, 140), "mc:slime_ball", [
        "mc:coal", "mc:charcoal", "mc:glowstone_dust", "mc:magma_cream", "mc:blaze_rod",
        "mc:blaze_powder", "mc:clay_ball", "mc:bone_meal", "mc:prismarine_shard",
        "mc:prismarine_crystals", "mc:honeycomb", "mc:nether_wart", "mc:chorus_fruit",
        "mc:wind_charge", "mc:breeze_rod", "mc:string", "mc:comparator", "mc:book",
        "mc:dragon_breath", "mc:nether_star", "mc:end_crystal"], True),
    ("AE2硅料", (120, 200, 200), "ae2:fluix_crystal", [
        "ae2:certus_quartz_crystal", "ae2:charged_certus_quartz_crystal", "ae2:certus_quartz_dust",
        "ae2:fluix_dust", "ae2:fluix_pearl", "ae2:printed_silicon", "ae2:quartz_glass"], True),
    ("AE2处理器", (150, 150, 230), "ae2:calculation_processor", [
        "ae2:logic_processor", "ae2:engineering_processor", "ae2:cell_component_1k", "ae2:cell_component_4k",
        "ae2:cell_component_16k", "ae2:cell_component_64k", "ae2:spatial_cell_component_2",
        "ae2:spatial_cell_component_16", "ae2:annihilation_core", "ae2:formation_core",
        "ae2:blank_pattern", "ae2:singularity", "ae2:quantum_entangled_singularity"], True),
]

missing = []
def load_icon(iid, size):
    if iid.startswith("mc:"):
        p = VAN_DIR + "mc_" + iid[3:] + ".png"
        if not os.path.exists(p): missing.append(iid); return None
        tex = Image.open(p).convert("RGBA")
    elif iid.startswith("ae2:"):
        p = AE2_DIR + "ae2_" + iid[4:] + ".png"
        if not os.path.exists(p): missing.append(iid); return None
        tex = Image.open(p).convert("RGBA")
    else:
        p = ITEM_DIR + iid + ".png"
        if not os.path.exists(p): p = BLOCK_DIR + iid + "_front.png"
        if not os.path.exists(p): missing.append(iid); return None
        tex = Image.open(p).convert("RGBA")
    if iid in BLOCKS:
        return cube(tex, size)
    return tex.resize((size, size), Image.NEAREST)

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
        tw, th = max(1, int(round(x1 - x0))), max(1, int(round(y1 - y0)))
        t = _shade(tex, f).resize((tw, th), Image.NEAREST)
        m = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(m).polygon([(p[0]-x0, p[1]-y0) for p in quad], fill=255)
        img.paste(t, (int(round(x0)), int(round(y0))), m)
    for q, f in [(right, 0.7), (left, 0.95), (top, 1.15)]:
        face(q, f)
    return img

# Background
img = Image.new("RGB", (W, H), (10, 14, 30))
d = ImageDraw.Draw(img, "RGBA")
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(10 + 10*t), int(14 + 4*t), int(30 + 14*t)))
import random
random.seed(7)
for _ in range(360):
    d.point((random.randint(0, W), random.randint(0, H)),
            fill=(255, 255, 255, random.randint(30, 120)))
for _ in range(16):
    x, y = random.randint(0, W), random.randint(0, H)
    d.line([(x, y), (x + 60, y - 30)], fill=(255, 255, 255, 18), width=1)

n = len(GROUPS)
R1 = 205
RING = [310, 338, 366, 394, 418]
ROUTER = [432, 452, 470, 486]
core_pos, leaf_pos = [], []
for gi, (name, color, core, leaves, outer) in enumerate(GROUPS):
    ang = -math.pi / 2 + gi * 2 * math.pi / n
    cx = CX + R1 * math.cos(ang); cy = CY + R1 * math.sin(ang)
    core_pos.append((cx, cy, color, name, outer))
    span = 2 * math.pi / n
    m = len(leaves)
    lp = []
    for li, lid in enumerate(leaves):
        span_f = 0.75 if outer else 0.68
        a = ang + (li - (m - 1) / 2) * (span * span_f / max(m - 1, 1))
        r = ROUTER[li % 4] if outer else RING[li % 5]
        lp.append((CX + r * math.cos(a), CY + r * math.sin(a), lid))
    leaf_pos.append(lp)

# Links
link = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ld = ImageDraw.Draw(link)
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([CX - 95, CY - 95, CX + 95, CY + 95], fill=(255, 214, 107, 40))
link = Image.alpha_composite(link, glow)
ld = ImageDraw.Draw(link)
for (cx, cy, color, name, outer), lp in zip(core_pos, leaf_pos):
    ld.line([(CX, CY), (cx, cy)], fill=color + (200,), width=3)
    for (lx, ly, lid) in lp:
        ld.line([(cx, cy), (lx, ly)], fill=color + (70 if not outer else 110,), width=1)
    for i in range(len(lp) - 1):
        ld.line([(lp[i][0], lp[i][1]), (lp[i+1][0], lp[i+1][1])], fill=color + (30,), width=1)
img = Image.alpha_composite(img.convert("RGBA"), link).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")

def paste(iid, x, y, size):
    ic = load_icon(iid, size)
    if ic is not None:
        d.ellipse([x - size*0.62, y - size*0.62, x + size*0.62, y + size*0.62],
                  fill=(16, 23, 38, 200))
        img.paste(ic, (int(x - ic.width/2), int(y - ic.height/2)), ic)

d.ellipse([CX - 56, CY - 56, CX + 56, CY + 56], fill=(18, 24, 42, 220), outline=(255, 214, 107, 230), width=3)
paste("creative_element", CX, CY, 74)
d.text((CX, CY + 60), "创造元件", font=font(BOLD, 22), fill=(255, 214, 107), anchor="mm")

placed = []
for gi, ((cx, cy, color, name, outer), lp) in enumerate(zip(core_pos, leaf_pos)):
    paste(GROUPS[gi][2], cx, cy, 28)
    placed.append((cx, cy, 28, name))
    d.text((cx, cy + 24), name, font=font(BOLD, 11), fill=color, anchor="mm")
    for (lx, ly, lid) in lp:
        paste(lid, lx, ly, 16)
        placed.append((lx, ly, 16, lid))

# overlap audit: center distance < 14 = real overlap
import math as _m
overlap = []
for i in range(len(placed)):
    x1, y1, s1, n1 = placed[i]
    for j in range(i + 1, len(placed)):
        x2, y2, s2, n2 = placed[j]
        if _m.hypot(x1 - x2, y1 - y2) < 14:
            overlap.append((n1, n2, round(_m.hypot(x1 - x2, y1 - y2), 1)))

d.text((W/2, 36), "AE2 光刻工艺 · 物品合成网络", font=font(BOLD, 30), fill=(232, 241, 255), anchor="mm")
d.text((W/2, 74), "Creative Element Progression Network", font=font(REG, 16), fill=(159, 180, 212), anchor="mm")

out = ROOT + "/docs/recipe_network.png"
img.save(out)
print("saved", out, img.size, "items:", sum(len(g[3]) for g in GROUPS),
      "missing:", missing, "overlaps:", len(overlap))
if overlap[:12]: print("  overlap sample:", overlap[:12])
