"""End-game item-network graph v3: finer groups, three radial layers, vanilla
raw materials on the outer ring. Real textures: mod item -> mod block front -> vanilla asset."""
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

def font(p, s): return ImageFont.truetype(p, s)

# (name, color, core_id, [leaf ids])  id prefix "mc:" -> vanilla asset
GROUPS = [
    ("矿石精炼链", (255, 107, 138), "lithonite_component", [
        "raw_lithonite", "crushed_lithonite", "lithonite_concentrate", "lithonite_sulfate",
        "lithonite_crude", "refined_lithonite_ingot", "raw_abyssal_lithonite",
        "crushed_abyssal_lithonite", "refined_abyssal_ingot", "abyssal_component",
        "raw_ender_lithonite", "crushed_ender_lithonite", "refined_ender_ingot", "ender_component",
        "raw_inferno_lithonite", "inferno_lithonite_shard", "inferno_lithonite_alloy"]),
    ("金属与粉末", (210, 150, 90), "copper_powder", [
        "cerium_oxide_powder", "cobalt_powder", "copper_powder", "gold_powder", "ruthenium_powder",
        "titanium_powder", "tungsten_powder", "silica_nanopowder", "tin_droplet"]),
    ("晶体光学靶材", (90, 200, 220), "lens_element", [
        "ultrapure_quartz_sand", "fused_silica_glass", "quartz_lens_blank", "polished_lens",
        "lens_element", "mask_blank", "mirror_coating", "quartz_crucible", "quartz_wafer_carrier",
        "euv_mask_blank", "reticle_pod"]),
    ("光敏掺杂材料", (170, 130, 255), "photoacid_generator", [
        "organics", "photoresist_resin", "sensitizer_dye", "quencher_molecule", "photoacid_generator",
        "adhesion_promoter", "arsenic_source", "boron_source", "phosphorus_source", "gallium_source",
        "plasma_source", "euv_tin_source"]),
    ("湿化学品", (110, 175, 230), "developer_bucket", [
        "positive_photoresist_bucket", "negative_photoresist_bucket", "arf_photoresist_bucket",
        "euv_photoresist_bucket", "buffered_hf_bucket", "cleaning_solution_bucket", "cmp_slurry_bucket",
        "copper_seed_solution_bucket", "dielectric_slurry_bucket", "electroplating_copper_bucket",
        "immersion_fluid_bucket", "plasma_etchant_bucket", "supercritical_co2_bucket",
        "solvent_stripper_bucket", "tungsten_slurry_bucket", "ultrapure_water_bucket",
        "topcoat_polymer_bucket", "underlayer_coat_bucket", "euv_release_agent_bucket"]),
    ("气体气瓶", (150, 165, 190), "silane_cylinder", [
        "ammonia_cylinder", "fluorine_cylinder", "chlorine_cylinder", "argon_cylinder",
        "hydrogen_cylinder", "oxygen_cylinder", "nitrogen_cylinder", "silane_gas_bucket",
        "ammonia_gas_bucket", "hydrogen_gas_bucket", "oxygen_gas_bucket", "nitrogen_gas_bucket",
        "argon_purge_bucket", "tin_plasma_bucket"]),
    ("晶圆制造", (63, 214, 200), "silicon_wafer", [
        "raw_silicon", "metallurgical_silicon", "polysilicon_chunk", "monocrystalline_silicon_ingot",
        "polished_silicon_wafer", "epitaxial_wafer", "oxidized_wafer", "nitride_wafer",
        "photoresist_wafer", "exposed_wafer", "developed_wafer", "etched_wafer", "doped_wafer",
        "annealed_wafer", "barrier_wafer", "copper_seed_wafer", "electroplated_wafer", "cmp_wafer",
        "test_wafer"]),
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
    ("工艺站与机器", (110, 224, 160), "assembly_bench", [
        "photolithography_machine", "duv_photolithography_machine", "euv_photolithography_machine",
        "board_assembler", "board_laminator", "board_sealer", "chemical_synthesizer", "cmp_polisher",
        "crystal_grower", "diffusion_furnace", "ion_implanter", "metrology_station", "pcb_line",
        "plasma_etcher", "plating_bath", "spin_coater"]),
    ("精密零件", (150, 230, 120), "vacuum_chamber", [
        "turbomolecular_pump", "cryogenic_pump", "mass_flow_controller", "vacuum_gauge",
        "vibration_isolator", "wafer_robot_arm", "wafer_tweezers", "precision_rail", "cleanroom_filter",
        "gas_manifold", "liquid_manifold", "temperature_controller", "rf_generator", "power_supply",
        "steel_frame", "wafer_stage", "mask_stage"]),
    ("合成 CPU", (120, 160, 255), "lithography_cpu_monitor", [
        "lithography_cpu_core_mk3", "lithography_cpu_parallel_mk3", "lithography_cpu_memory_mk3"]),
    ("工具与手册", (230, 180, 110), "lithonite_pickaxe", [
        "lithonite_axe", "lithonite_shovel", "lithonite_hoe", "lithonite_sword",
        "litho_multimeter", "lithography_manual"]),
    ("原版基础材料", (150, 185, 215), "mc:iron_ingot", [
        "mc:copper_ingot", "mc:gold_ingot", "mc:iron_nugget", "mc:gold_nugget", "mc:raw_iron",
        "mc:raw_copper", "mc:raw_gold", "mc:diamond", "mc:redstone", "mc:quartz", "mc:lapis_lazuli",
        "mc:emerald", "mc:amethyst_shard", "mc:netherite_scrap", "mc:ender_pearl", "mc:coal",
        "mc:charcoal", "mc:glowstone_dust", "mc:magma_cream", "mc:blaze_rod", "mc:blaze_powder",
        "mc:slime_ball", "mc:clay_ball", "mc:bone_meal", "mc:prismarine_shard", "mc:prismarine_crystals",
        "mc:honeycomb", "mc:nether_wart", "mc:chorus_fruit", "mc:ghast_tear", "mc:wind_charge",
        "mc:breeze_rod", "mc:string", "mc:comparator", "mc:obsidian", "mc:diamond_block",
        "mc:redstone_block", "mc:lapis_block", "mc:glass", "mc:andesite", "mc:tuff", "mc:cobblestone",
        "mc:cobbled_deepslate", "mc:terracotta", "mc:soul_sand", "mc:sand", "mc:sea_lantern",
        "mc:ice", "mc:amethyst_block"]),
]

missing = []
def load_icon(iid, size):
    if iid.startswith("mc:"):
        p = VAN_DIR + "mc_" + iid[3:] + ".png"
        if not os.path.exists(p): missing.append(iid); return None
        return Image.open(p).convert("RGBA").resize((size, size), Image.NEAREST)
    p = ITEM_DIR + iid + ".png"
    if not os.path.exists(p): p = BLOCK_DIR + iid + "_front.png"
    if not os.path.exists(p): missing.append(iid); return None
    return Image.open(p).convert("RGBA").resize((size, size), Image.NEAREST)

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

groups = GROUPS
n = len(groups)
R1 = 170
RING = [330, 375, 420]
R3 = 475
core_pos, leaf_pos, van_pos = [], [], []
for gi, (name, color, core, leaves) in enumerate(groups):
    ang = -math.pi / 2 + gi * 2 * math.pi / n
    cx = CX + R1 * math.cos(ang); cy = CY + R1 * math.sin(ang)
    core_pos.append((cx, cy, color, name))
    is_van = name == "原版基础材料"
    span = 2 * math.pi / n
    m = len(leaves)
    lp = []
    for li, lid in enumerate(leaves):
        if is_van:
            a = -math.pi / 2 + li * 2 * math.pi / m
            van_pos.append((CX + R3 * math.cos(a), CY + R3 * math.sin(a), lid, gi))
        else:
            a = ang + (li - (m - 1) / 2) * (span * 0.8 / max(m - 1, 1))
            r = RING[li % 3]
            lp.append((CX + r * math.cos(a), CY + r * math.sin(a), lid))
    leaf_pos.append(lp)

# Links
link = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ld = ImageDraw.Draw(link)
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([CX - 95, CY - 95, CX + 95, CY + 95], fill=(255, 214, 107, 40))
link = Image.alpha_composite(link, glow)
ld = ImageDraw.Draw(link)
for (cx, cy, color, name), lp in zip(core_pos, leaf_pos):
    ld.line([(CX, CY), (cx, cy)], fill=color + (200,), width=3)
    for (lx, ly, lid) in lp:
        ld.line([(cx, cy), (lx, ly)], fill=color + (70,), width=1)
    for i in range(len(lp) - 1):
        ld.line([(lp[i][0], lp[i][1]), (lp[i+1][0], lp[i+1][1])], fill=color + (30,), width=1)
# vanilla core -> outer ring materials
van_core = core_pos[len(leaf_pos) - 1]
vx, vy, vcolor, _ = van_core
for (px, py, lid, gi) in van_pos:
    ld.line([(vx, vy), (px, py)], fill=vcolor + (110,), width=1)
img = Image.alpha_composite(img.convert("RGBA"), link).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")

def paste(iid, x, y, size):
    ic = load_icon(iid, size)
    if ic is not None:
        d.ellipse([x - size*0.62, y - size*0.62, x + size*0.62, y + size*0.62],
                  fill=(16, 23, 38, 200))
        img.paste(ic, (int(x - size/2), int(y - size/2)), ic)

# Central node
d.ellipse([CX - 56, CY - 56, CX + 56, CY + 56], fill=(18, 24, 42, 220), outline=(255, 214, 107, 230), width=3)
paste("creative_element", CX, CY, 74)
d.text((CX, CY + 60), "创造元件", font=font(BOLD, 22), fill=(255, 214, 107), anchor="mm")

placed = []
for gi, ((cx, cy, color, name), lp) in enumerate(zip(core_pos, leaf_pos)):
    paste(groups[gi][2], cx, cy, 38)
    placed.append((cx, cy, 38, name))
    d.text((cx, cy + 29), name, font=font(BOLD, 15), fill=color, anchor="mm")
    for (lx, ly, lid) in lp:
        paste(lid, lx, ly, 18)
        placed.append((lx, ly, 18, lid))

for (px, py, lid, gi) in van_pos:
    paste(lid, px, py, 18)
    placed.append((px, py, 18, lid))

# overlap audit
import math as _m
overlap = []
for i in range(len(placed)):
    x1, y1, s1, n1 = placed[i]
    for j in range(i + 1, len(placed)):
        x2, y2, s2, n2 = placed[j]
        dist = _m.hypot(x1 - x2, y1 - y2)
        if dist < 16:
            overlap.append((n1, n2, round(dist, 1)))

d.text((W/2, 36), "AE2 光刻工艺 · 物品合成网络", font=font(BOLD, 30), fill=(232, 241, 255), anchor="mm")
d.text((W/2, 74), "Creative Element Progression Network", font=font(REG, 16), fill=(159, 180, 212), anchor="mm")

out = ROOT + "/docs/recipe_network.png"
img.save(out)
print("saved", out, img.size, "items:", sum(len(g[3]) for g in GROUPS),
      "missing:", missing, "overlaps:", len(overlap))
if overlap[:12]: print("  overlap sample:", overlap[:12])
