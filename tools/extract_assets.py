"""Extract vanilla + AE2 material textures used by recipes into local asset dirs.
Re-run after adding new recipe materials. Vanilla: minecraft client jar; AE2: .research/ae2.jar."""
import zipfile, os

ROOT = "/home/user/Doubao/chats/38460803055949314/ae2-lithography"
VAN_JAR = "/home/user/.gradle/caches/neoformruntime/artifacts/minecraft_1.21.1_client.jar"
AE2_JAR = ROOT + "/.research/ae2.jar"
VAN_DIR = ROOT + "/tools/vanilla_assets"
AE2_DIR = ROOT + "/tools/ae2_assets"
os.makedirs(VAN_DIR, exist_ok=True)
os.makedirs(AE2_DIR, exist_ok=True)

# (vanilla id, kind)  kind: I item, B block
VANILLA = [
    ("iron_ingot", "I"), ("copper_ingot", "I"), ("gold_ingot", "I"),
    ("iron_nugget", "I"), ("gold_nugget", "I"), ("raw_iron", "I"), ("raw_copper", "I"),
    ("raw_gold", "I"), ("diamond", "I"), ("redstone", "I"), ("quartz", "I"),
    ("lapis_lazuli", "I"), ("emerald", "I"), ("amethyst_shard", "I"),
    ("netherite_scrap", "I"), ("netherite_ingot", "I"), ("ender_pearl", "I"),
    ("coal", "I"), ("charcoal", "I"), ("glowstone_dust", "I"), ("magma_cream", "I"),
    ("blaze_rod", "I"), ("blaze_powder", "I"), ("slime_ball", "I"), ("clay_ball", "I"),
    ("bone_meal", "I"), ("prismarine_shard", "I"), ("prismarine_crystals", "I"),
    ("honeycomb", "I"), ("nether_wart", "I"), ("chorus_fruit", "I"), ("ghast_tear", "I"),
    ("wind_charge", "I"), ("breeze_rod", "I"), ("string", "I"), ("comparator", "I"),
    ("book", "I"), ("dragon_breath", "I"), ("echo_shard", "I"), ("end_crystal", "I"),
    ("ender_eye", "I"), ("nether_star", "I"),
    # blocks
    ("obsidian", "B"), ("diamond_block", "B"), ("redstone_block", "B"), ("lapis_block", "B"),
    ("glass", "B"), ("andesite", "B"), ("tuff", "B"), ("cobblestone", "B"),
    ("cobbled_deepslate", "B"), ("terracotta", "B"), ("soul_sand", "B"), ("sand", "B"),
    ("sea_lantern", "B"), ("ice", "B"), ("amethyst_block", "B"), ("quartz_block", "B"),
    ("blackstone", "B"), ("crying_obsidian", "B"), ("end_stone", "B"), ("glowstone", "B"),
    ("white_wool", "B"), ("piston", "B"),
    ("water_bucket", "I"),
]

# AE2 id -> jar-relative item texture path
AE2 = {
    "calculation_processor": "item/calculation_processor.png",
    "logic_processor": "item/logic_processor.png",
    "engineering_processor": "item/engineering_processor_press.png",
    "certus_quartz_crystal": "item/certus_quartz_crystal.png",
    "charged_certus_quartz_crystal": "item/certus_quartz_crystal_charged.png",
    "certus_quartz_dust": "item/certus_quartz_dust.png",
    "fluix_crystal": "item/fluix_crystal.png",
    "fluix_dust": "item/fluix_dust.png",
    "fluix_pearl": "item/fluix_pearl.png",
    "printed_silicon": "item/printed_silicon.png",
    "quartz_glass": "item/unused/quartz_glass.png",
    "cell_component_1k": "item/cell_component_1k.png",
    "cell_component_4k": "item/cell_component_4k.png",
    "cell_component_16k": "item/cell_component_16k.png",
    "cell_component_64k": "item/cell_component_64k.png",
    "spatial_cell_component_2": "item/spatial_cell_component_2.png",
    "spatial_cell_component_16": "item/spatial_cell_component_16.png",
    "annihilation_core": "item/annihilation_core.png",
    "formation_core": "item/formation_core.png",
    "blank_pattern": "item/blank_pattern.png",
    "singularity": "item/singularity.png",
    "quantum_entangled_singularity": "item/quantum_entangled_singularity.png",
    "advanced_card": "item/advanced_card.png",
    "energy_card": "item/card_energy.png",
    "speed_card": "item/card_speed.png",
    "energy_cell": "block/energy_cell_0.png",
    "dense_energy_cell": "block/dense_energy_cell_0.png",
    "wireless_receiver": "item/wireless_receiver.png",
}

def extract(jar, src, dst):
    z = zipfile.ZipFile(jar)
    if src not in z.namelist():
        return False
    open(dst, "wb").write(z.read(src))
    return True

VAN_ALIAS = {"quartz_block": "block/quartz_block_side.png", "piston": "block/piston_side.png"}

van_miss, ae2_miss = [], []
zv = zipfile.ZipFile(VAN_JAR)
for vid, kind in VANILLA:
    sub = "item" if kind == "I" else "block"
    if vid in VAN_ALIAS:
        src = f"assets/minecraft/textures/{VAN_ALIAS[vid]}"
    else:
        src = f"assets/minecraft/textures/{sub}/{vid}.png"
    dst = f"{VAN_DIR}/mc_{vid}.png"
    if not extract(VAN_JAR, src, dst):
        van_miss.append(vid)

for aid, rel in AE2.items():
    src = f"assets/ae2/textures/{rel}"
    dst = f"{AE2_DIR}/ae2_{aid}.png"
    if not extract(AE2_JAR, src, dst):
        ae2_miss.append(aid)

print("vanilla extracted:", len(VANILLA) - len(van_miss), "missing:", van_miss)
print("ae2 extracted:", len(AE2) - len(ae2_miss), "missing:", ae2_miss)
