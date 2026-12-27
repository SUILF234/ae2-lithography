"""End-game item-network graph v2: all base materials, parts and machines placed
on clean radial arcs. Real mod textures; item dir first, block front as fallback."""
import math, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 900
CX, CY = W / 2, 470
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
ITEM_DIR = "/home/user/Doubao/chats/38460803055949314/ae2-lithography/src/main/resources/assets/ae2lithography/textures/item/"
BLOCK_DIR = "/home/user/Doubao/chats/38460803055949314/ae2-lithography/src/main/resources/assets/ae2lithography/textures/block/"

def font(p, s): return ImageFont.truetype(p, s)

# (name, color, core_id, [leaf ids])  -- block ids fall back to {id}_front.png
GROUPS = [
    ("矿石精炼链", (255, 107, 138), "lithonite_component", [
        "raw_lithonite", "crushed_lithonite", "lithonite_concentrate", "lithonite_sulfate",
        "lithonite_crude", "refined_lithonite_ingot", "raw_abyssal_lithonite",
        "crushed_abyssal_lithonite", "refined_abyssal_ingot", "abyssal_component",
        "raw_ender_lithonite", "crushed_ender_lithonite", "refined_ender_ingot", "ender_component",
        "raw_inferno_lithonite", "inferno_lithonite_shard", "inferno_lithonite_alloy"]),
    ("基础材料", (210, 150, 90), "fused_silica_glass", [
        "cerium_oxide_powder", "cobalt_powder", "copper_powder", "gold_powder", "ruthenium_powder",
        "titanium_powder", "tungsten_powder", "silica_nanopowder", "ultrapure_quartz_sand", "organics",
        "photoresist_resin", "sensitizer_dye", "quencher_molecule", "photoacid_generator",
        "arsenic_source", "boron_source", "phosphorus_source", "gallium_source", "plasma_source",
        "euv_tin_source", "tin_droplet", "adhesion_promoter", "mirror_coating", "quartz_lens_blank",
        "mask_blank", "lithography_manual"]),
    ("化学品耗材", (120, 190, 220), "developer_bucket", [
        "positive_photoresist_bucket", "negative_photoresist_bucket", "arf_photoresist_bucket",
        "euv_photoresist_bucket", "buffered_hf_bucket", "cleaning_solution_bucket", "cmp_slurry_bucket",
        "copper_seed_solution_bucket", "dielectric_slurry_bucket", "doping_gas_bucket",
        "electroplating_copper_bucket", "immersion_fluid_bucket", "plasma_etchant_bucket",
        "supercritical_co2_bucket", "solvent_stripper_bucket", "tungsten_slurry_bucket",
        "ultrapure_water_bucket"]),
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
    ("机器与零件", (110, 224, 160), "assembly_bench", [
        "vacuum_chamber", "crystal_grower", "cryogenic_pump", "cmp_polisher",
        "turbomolecular_pump", "diffusion_furnace", "vacuum_gauge", "spin_coater",
        "vibration_isolator", "plasma_etcher", "wafer_stage", "ion_implanter",
        "wafer_robot_arm", "plating_bath", "wafer_tweezers", "metrology_station",
        "precision_rail", "pcb_line", "cleanroom_filter", "board_assembler",
        "gas_manifold", "board_laminator", "liquid_manifold", "board_sealer",
        "mass_flow_controller", "chemical_synthesizer", "temperature_controller",
        "photolithography_machine", "rf_generator", "duv_photolithography_machine",
        "power_supply", "euv_photolithography_machine", "quartz_crucible", "reticle_pod"]),
]

def load_icon(iid, size):
    p = ITEM_DIR + iid + ".png"
    if not os.path.exists(p):
        p = BLOCK_DIR + iid + "_front.png"
    if not os.path.exists(p):
        return None
    return Image.open(p).convert("RGBA").resize((size, size), Image.NEAREST)

# Background
img = Image.new("RGB", (W, H), (10, 14, 30))
d = ImageDraw.Draw(img, "RGBA")
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(10 + 10*t), int(14 + 4*t), int(30 + 14*t)))
import random
random.seed(7)
for _ in range(320):
    d.point((random.randint(0, W), random.randint(0, H)),
            fill=(255, 255, 255, random.randint(30, 120)))
for _ in range(14):
    x, y = random.randint(0, W), random.randint(0, H)
    d.line([(x, y), (x + 60, y - 30)], fill=(255, 255, 255, 18), width=1)

n = len(GROUPS)
R1, R2 = 150, 355
core_pos, leaf_pos = [], []
for gi, (name, color, core, leaves) in enumerate(GROUPS):
    ang = -math.pi / 2 + gi * 2 * math.pi / n
    cx = CX + R1 * math.cos(ang); cy = CY + R1 * math.sin(ang)
    core_pos.append((cx, cy, color, name))
    span = 2 * math.pi / n
    m = len(leaves)
    lp = []
    for li, lid in enumerate(leaves):
        a = ang + (li - (m - 1) / 2) * (span * 0.78 / max(m - 1, 1))
        lx = CX + R2 * math.cos(a); ly = CY + R2 * math.sin(a)
        lp.append((lx, ly, lid))
    leaf_pos.append(lp)

# Links
link = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ld = ImageDraw.Draw(link)
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([CX - 90, CY - 90, CX + 90, CY + 90], fill=(255, 214, 107, 40))
link = Image.alpha_composite(link, glow)
ld = ImageDraw.Draw(link)
for (cx, cy, color, name), lp in zip(core_pos, leaf_pos):
    ld.line([(CX, CY), (cx, cy)], fill=color + (200,), width=3)
    for (lx, ly, lid) in lp:
        ld.line([(cx, cy), (lx, ly)], fill=color + (80,), width=1)
    for i in range(len(lp) - 1):
        ld.line([(lp[i][0], lp[i][1]), (lp[i+1][0], lp[i+1][1])], fill=color + (35,), width=1)
img = Image.alpha_composite(img.convert("RGBA"), link).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")

def paste(iid, x, y, size):
    ic = load_icon(iid, size)
    if ic is not None:
        d.ellipse([x - size*0.62, y - size*0.62, x + size*0.62, y + size*0.62],
                  fill=(16, 23, 38, 200))
        img.paste(ic, (int(x - size/2), int(y - size/2)), ic)

# Central node
d.ellipse([CX - 52, CY - 52, CX + 52, CY + 52], fill=(18, 24, 42, 220), outline=(255, 214, 107, 230), width=3)
paste("creative_element", CX, CY, 72)
d.text((CX, CY + 56), "创造元件", font=font(BOLD, 22), fill=(255, 214, 107), anchor="mm")

for gi, ((cx, cy, color, name), lp) in enumerate(zip(core_pos, leaf_pos)):
    paste(GROUPS[gi][2], cx, cy, 42)
    d.text((cx, cy + 30), name, font=font(BOLD, 16), fill=color, anchor="mm")
    for (lx, ly, lid) in lp:
        paste(lid, lx, ly, 24)

d.text((W/2, 34), "AE2 光刻工艺 · 物品合成网络", font=font(BOLD, 28), fill=(232, 241, 255), anchor="mm")
d.text((W/2, 70), "Creative Element Progression Network", font=font(REG, 15), fill=(159, 180, 212), anchor="mm")

out = "/home/user/Doubao/chats/38460803055949314/ae2-lithography/docs/recipe_network.png"
img.save(out)
print("saved", out, img.size, "items:", sum(len(g[3]) for g in GROUPS))
