package com.ae2lithography.registry;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

import com.ae2lithography.AE2Lithography;
import com.ae2lithography.item.BoardFamily;
import com.ae2lithography.item.BoardItem;
import com.ae2lithography.item.CalibratorItem;
import com.ae2lithography.item.GuideBookItem;
import com.ae2lithography.item.LithoniteTier;
import com.ae2lithography.item.UpgradeModuleItem;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;

import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.HoeItem;
import net.minecraft.world.item.PickaxeItem;
import net.minecraft.world.item.ShovelItem;
import net.minecraft.world.item.SwordItem;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModItems {
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(AE2Lithography.MODID);
    public static final Map<String, DeferredItem<? extends Item>> ALL = new LinkedHashMap<>();

    public static final DeferredItem<Item> RAW_SILICON = register("raw_silicon", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> METALLURGICAL_SILICON = register("metallurgical_silicon", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> POLYSILICON_CHUNK = register("polysilicon_chunk", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> MONOCRYSTALLINE_SILICON_INGOT = register("monocrystalline_silicon_ingot", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> SILICON_WAFER = register("silicon_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> POLISHED_SILICON_WAFER = register("polished_silicon_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> EPITAXIAL_WAFER = register("epitaxial_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> OXIDIZED_WAFER = register("oxidized_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> NITRIDE_WAFER = register("nitride_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> PHOTORESIST_WAFER = register("photoresist_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> EXPOSED_WAFER = register("exposed_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> DEVELOPED_WAFER = register("developed_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ETCHED_WAFER = register("etched_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> DOPED_WAFER = register("doped_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ANNEALED_WAFER = register("annealed_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> BARRIER_WAFER = register("barrier_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> COPPER_SEED_WAFER = register("copper_seed_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ELECTROPLATED_WAFER = register("electroplated_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> CMP_WAFER = register("cmp_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> TEST_WAFER = register("test_wafer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> GOOD_DIE = register("good_die", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> LOGIC_DIE = register("logic_die", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> MEMORY_DIE = register("memory_die", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> PHOTONIC_DIE = register("photonic_die", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> QUANTUM_DIE = register("quantum_die", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ACCELERATOR_DIE = register("accelerator_die", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ORGANICS = register("organics", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> PHOTORESIST_RESIN = register("photoresist_resin", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> PHOTOACID_GENERATOR = register("photoacid_generator", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> QUENCHER_MOLECULE = register("quencher_molecule", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> SENSITIZER_DYE = register("sensitizer_dye", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ADHESION_PROMOTER = register("adhesion_promoter", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> CERIUM_OXIDE_POWDER = register("cerium_oxide_powder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> SILICA_NANOPOWDER = register("silica_nanopowder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ULTRAPURE_QUARTZ_SAND = register("ultrapure_quartz_sand", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> QUARTZ_CRUCIBLE = register("quartz_crucible", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> BORON_SOURCE = register("boron_source", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> PHOSPHORUS_SOURCE = register("phosphorus_source", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ARSENIC_SOURCE = register("arsenic_source", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> GALLIUM_SOURCE = register("gallium_source", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> COPPER_POWDER = register("copper_powder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> COBALT_POWDER = register("cobalt_powder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> TUNGSTEN_POWDER = register("tungsten_powder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> RUTHENIUM_POWDER = register("ruthenium_powder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> TITANIUM_POWDER = register("titanium_powder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> GOLD_POWDER = register("gold_powder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> TIN_DROPLET = register("tin_droplet", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> SILANE_CYLINDER = register("silane_cylinder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> AMMONIA_CYLINDER = register("ammonia_cylinder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> FLUORINE_CYLINDER = register("fluorine_cylinder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> CHLORINE_CYLINDER = register("chlorine_cylinder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ARGON_CYLINDER = register("argon_cylinder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> HYDROGEN_CYLINDER = register("hydrogen_cylinder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> OXYGEN_CYLINDER = register("oxygen_cylinder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> NITROGEN_CYLINDER = register("nitrogen_cylinder", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> UV_LAMP_MODULE = register("uv_lamp_module", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> FUSED_SILICA_GLASS = register("fused_silica_glass", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> QUARTZ_LENS_BLANK = register("quartz_lens_blank", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> POLISHED_LENS = register("polished_lens", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> LENS_ELEMENT = register("lens_element", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> MIRROR_COATING = register("mirror_coating", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> DUV_LASER_MODULE = register("duv_laser_module", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> EUV_COLLECTOR_MIRROR = register("euv_collector_mirror", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> EUV_TIN_SOURCE = register("euv_tin_source", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> EUV_DRIVE_LASER = register("euv_drive_laser", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> DUV_PROJECTION_LENS = register("duv_projection_lens", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> EUV_PROJECTION_LENS = register("euv_projection_lens", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> MASK_BLANK = register("mask_blank", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> DUV_PHOTOMASK = register("duv_photomask", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> EUV_MASK_BLANK = register("euv_mask_blank", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> EUV_PHOTOMASK = register("euv_photomask", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> EUV_PELLICLE = register("euv_pellicle", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> PELLICLE_FRAME = register("pellicle_frame", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> STEEL_FRAME = register("steel_frame", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> PRECISION_RAIL = register("precision_rail", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> VIBRATION_ISOLATOR = register("vibration_isolator", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> WAFER_STAGE = register("wafer_stage", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> MASK_STAGE = register("mask_stage", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> VACUUM_CHAMBER = register("vacuum_chamber", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> TURBOMOLECULAR_PUMP = register("turbomolecular_pump", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> CRYOGENIC_PUMP = register("cryogenic_pump", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> MASS_FLOW_CONTROLLER = register("mass_flow_controller", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> VACUUM_GAUGE = register("vacuum_gauge", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> TEMPERATURE_CONTROLLER = register("temperature_controller", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> RF_GENERATOR = register("rf_generator", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> PLASMA_SOURCE = register("plasma_source", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> GAS_MANIFOLD = register("gas_manifold", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> LIQUID_MANIFOLD = register("liquid_manifold", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> CLEANROOM_FILTER = register("cleanroom_filter", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> WAFER_ROBOT_ARM = register("wafer_robot_arm", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ALIGNMENT_SYSTEM = register("alignment_system", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> POWER_SUPPLY = register("power_supply", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> BEAM_SHAPER = register("beam_shaper", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> COPPER_CLAD_LAMINATE = register("copper_clad_laminate", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> BASE_CIRCUIT_BOARD = register("base_circuit_board", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> SINGLE_SIDED_PCB = register("single_sided_pcb", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> DOUBLE_SIDED_PCB = register("double_sided_pcb", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> FLEXIBLE_PCB = register("flexible_pcb", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> MULTILAYER_PCB = register("multilayer_pcb", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> CERAMIC_PCB = register("ceramic_pcb", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> SILICON_INTERPOSER = register("silicon_interposer", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> HDI_PCB = register("hdi_pcb", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> IC_SUBSTRATE = register("ic_substrate", () -> new Item(new Item.Properties()));
    public static final DeferredItem<GuideBookItem> LITHOGRAPHY_MANUAL = register("lithography_manual", () -> new GuideBookItem(new Item.Properties().stacksTo(1).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<CalibratorItem> LITHO_MULTIMETER = register("litho_multimeter", () -> new CalibratorItem(new Item.Properties().stacksTo(1)));
    public static final DeferredItem<Item> WAFER_TWEEZERS = register("wafer_tweezers", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> QUARTZ_WAFER_CARRIER = register("quartz_wafer_carrier", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> RETICLE_POD = register("reticle_pod", () -> new Item(new Item.Properties()));
    public static final DeferredItem<PickaxeItem> LITHONITE_PICKAXE = register("lithonite_pickaxe", () -> new PickaxeItem(LithoniteTier.INSTANCE, new Item.Properties().stacksTo(1)));
    public static final DeferredItem<AxeItem> LITHONITE_AXE = register("lithonite_axe", () -> new AxeItem(LithoniteTier.INSTANCE, new Item.Properties().stacksTo(1)));
    public static final DeferredItem<ShovelItem> LITHONITE_SHOVEL = register("lithonite_shovel", () -> new ShovelItem(LithoniteTier.INSTANCE, new Item.Properties().stacksTo(1)));
    public static final DeferredItem<HoeItem> LITHONITE_HOE = register("lithonite_hoe", () -> new HoeItem(LithoniteTier.INSTANCE, new Item.Properties().stacksTo(1)));
    public static final DeferredItem<SwordItem> LITHONITE_SWORD = register("lithonite_sword", () -> new SwordItem(LithoniteTier.INSTANCE, new Item.Properties().stacksTo(1)));
    public static final DeferredItem<BoardItem> CONTROLLER_BOARD_MK1 = registerBoard("controller_board_mk1", BoardFamily.CONTROLLER, 1);
    public static final DeferredItem<BoardItem> CONTROLLER_BOARD_MK2 = registerBoard("controller_board_mk2", BoardFamily.CONTROLLER, 2);
    public static final DeferredItem<BoardItem> CONTROLLER_BOARD_MK3 = registerBoard("controller_board_mk3", BoardFamily.CONTROLLER, 3);
    public static final DeferredItem<BoardItem> DRIVE_BOARD_MK1 = registerBoard("drive_board_mk1", BoardFamily.DRIVE, 1);
    public static final DeferredItem<BoardItem> DRIVE_BOARD_MK2 = registerBoard("drive_board_mk2", BoardFamily.DRIVE, 2);
    public static final DeferredItem<BoardItem> DRIVE_BOARD_MK3 = registerBoard("drive_board_mk3", BoardFamily.DRIVE, 3);
    public static final DeferredItem<BoardItem> CRAFTING_BOARD_MK1 = registerBoard("crafting_board_mk1", BoardFamily.CRAFTING, 1);
    public static final DeferredItem<BoardItem> CRAFTING_BOARD_MK2 = registerBoard("crafting_board_mk2", BoardFamily.CRAFTING, 2);
    public static final DeferredItem<BoardItem> CRAFTING_BOARD_MK3 = registerBoard("crafting_board_mk3", BoardFamily.CRAFTING, 3);
    public static final DeferredItem<BoardItem> PATTERN_PROVIDER_BOARD_MK1 = registerBoard("pattern_provider_board_mk1", BoardFamily.PATTERN_PROVIDER, 1);
    public static final DeferredItem<BoardItem> PATTERN_PROVIDER_BOARD_MK2 = registerBoard("pattern_provider_board_mk2", BoardFamily.PATTERN_PROVIDER, 2);
    public static final DeferredItem<BoardItem> PATTERN_PROVIDER_BOARD_MK3 = registerBoard("pattern_provider_board_mk3", BoardFamily.PATTERN_PROVIDER, 3);
    public static final DeferredItem<BoardItem> INTERFACE_BOARD_MK1 = registerBoard("interface_board_mk1", BoardFamily.INTERFACE, 1);
    public static final DeferredItem<BoardItem> INTERFACE_BOARD_MK2 = registerBoard("interface_board_mk2", BoardFamily.INTERFACE, 2);
    public static final DeferredItem<BoardItem> INTERFACE_BOARD_MK3 = registerBoard("interface_board_mk3", BoardFamily.INTERFACE, 3);
    public static final DeferredItem<BoardItem> MOLECULAR_ASSEMBLER_BOARD_MK1 = registerBoard("molecular_assembler_board_mk1", BoardFamily.MOLECULAR_ASSEMBLER, 1);
    public static final DeferredItem<BoardItem> MOLECULAR_ASSEMBLER_BOARD_MK2 = registerBoard("molecular_assembler_board_mk2", BoardFamily.MOLECULAR_ASSEMBLER, 2);
    public static final DeferredItem<BoardItem> MOLECULAR_ASSEMBLER_BOARD_MK3 = registerBoard("molecular_assembler_board_mk3", BoardFamily.MOLECULAR_ASSEMBLER, 3);
    public static final DeferredItem<BoardItem> INSCRIBER_BOARD_MK1 = registerBoard("inscriber_board_mk1", BoardFamily.INSCRIBER, 1);
    public static final DeferredItem<BoardItem> INSCRIBER_BOARD_MK2 = registerBoard("inscriber_board_mk2", BoardFamily.INSCRIBER, 2);
    public static final DeferredItem<BoardItem> INSCRIBER_BOARD_MK3 = registerBoard("inscriber_board_mk3", BoardFamily.INSCRIBER, 3);
    public static final DeferredItem<BoardItem> CHARGER_BOARD_MK1 = registerBoard("charger_board_mk1", BoardFamily.CHARGER, 1);
    public static final DeferredItem<BoardItem> CHARGER_BOARD_MK2 = registerBoard("charger_board_mk2", BoardFamily.CHARGER, 2);
    public static final DeferredItem<BoardItem> CHARGER_BOARD_MK3 = registerBoard("charger_board_mk3", BoardFamily.CHARGER, 3);
    public static final DeferredItem<BoardItem> ENERGY_BOARD_MK1 = registerBoard("energy_board_mk1", BoardFamily.ENERGY, 1);
    public static final DeferredItem<BoardItem> ENERGY_BOARD_MK2 = registerBoard("energy_board_mk2", BoardFamily.ENERGY, 2);
    public static final DeferredItem<BoardItem> ENERGY_BOARD_MK3 = registerBoard("energy_board_mk3", BoardFamily.ENERGY, 3);
    public static final DeferredItem<BoardItem> IO_PORT_BOARD_MK1 = registerBoard("io_port_board_mk1", BoardFamily.IO_PORT, 1);
    public static final DeferredItem<BoardItem> IO_PORT_BOARD_MK2 = registerBoard("io_port_board_mk2", BoardFamily.IO_PORT, 2);
    public static final DeferredItem<BoardItem> IO_PORT_BOARD_MK3 = registerBoard("io_port_board_mk3", BoardFamily.IO_PORT, 3);
    public static final DeferredItem<BoardItem> SPATIAL_IO_BOARD_MK1 = registerBoard("spatial_io_board_mk1", BoardFamily.SPATIAL_IO, 1);
    public static final DeferredItem<BoardItem> SPATIAL_IO_BOARD_MK2 = registerBoard("spatial_io_board_mk2", BoardFamily.SPATIAL_IO, 2);
    public static final DeferredItem<BoardItem> SPATIAL_IO_BOARD_MK3 = registerBoard("spatial_io_board_mk3", BoardFamily.SPATIAL_IO, 3);
    public static final DeferredItem<BoardItem> WIRELESS_BOARD_MK1 = registerBoard("wireless_board_mk1", BoardFamily.WIRELESS, 1);
    public static final DeferredItem<BoardItem> WIRELESS_BOARD_MK2 = registerBoard("wireless_board_mk2", BoardFamily.WIRELESS, 2);
    public static final DeferredItem<BoardItem> WIRELESS_BOARD_MK3 = registerBoard("wireless_board_mk3", BoardFamily.WIRELESS, 3);
    public static final DeferredItem<BoardItem> GROWTH_ACCELERATOR_BOARD_MK1 = registerBoard("growth_accelerator_board_mk1", BoardFamily.GROWTH_ACCELERATOR, 1);
    public static final DeferredItem<BoardItem> GROWTH_ACCELERATOR_BOARD_MK2 = registerBoard("growth_accelerator_board_mk2", BoardFamily.GROWTH_ACCELERATOR, 2);
    public static final DeferredItem<BoardItem> GROWTH_ACCELERATOR_BOARD_MK3 = registerBoard("growth_accelerator_board_mk3", BoardFamily.GROWTH_ACCELERATOR, 3);
    public static final DeferredItem<BoardItem> CONDENSER_BOARD_MK1 = registerBoard("condenser_board_mk1", BoardFamily.CONDENSER, 1);
    public static final DeferredItem<BoardItem> CONDENSER_BOARD_MK2 = registerBoard("condenser_board_mk2", BoardFamily.CONDENSER, 2);
    public static final DeferredItem<BoardItem> CONDENSER_BOARD_MK3 = registerBoard("condenser_board_mk3", BoardFamily.CONDENSER, 3);
    public static final DeferredItem<BoardItem> CRYSTAL_RESONANCE_BOARD_MK1 = registerBoard("crystal_resonance_board_mk1", BoardFamily.CRYSTAL_RESONANCE, 1);
    public static final DeferredItem<BoardItem> CRYSTAL_RESONANCE_BOARD_MK2 = registerBoard("crystal_resonance_board_mk2", BoardFamily.CRYSTAL_RESONANCE, 2);
    public static final DeferredItem<BoardItem> CRYSTAL_RESONANCE_BOARD_MK3 = registerBoard("crystal_resonance_board_mk3", BoardFamily.CRYSTAL_RESONANCE, 3);
    public static final DeferredItem<Item> RAW_LITHONITE = register("raw_lithonite", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> CRUSHED_LITHONITE = register("crushed_lithonite", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> LITHONITE_CONCENTRATE = register("lithonite_concentrate", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> LITHONITE_SULFATE = register("lithonite_sulfate", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> LITHONITE_CRUDE = register("lithonite_crude", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> REFINED_LITHONITE_INGOT = register("refined_lithonite_ingot", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> RAW_INFERNO_LITHONITE = register("raw_inferno_lithonite", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> INFERNO_LITHONITE_SHARD = register("inferno_lithonite_shard", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> INFERNO_LITHONITE_ALLOY = register("inferno_lithonite_alloy", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> LITHONITE_COMPONENT = register("lithonite_component", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> RAW_ABYSSAL_LITHONITE = register("raw_abyssal_lithonite", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> CRUSHED_ABYSSAL_LITHONITE = register("crushed_abyssal_lithonite", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> REFINED_ABYSSAL_INGOT = register("refined_abyssal_ingot", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ABYSSAL_COMPONENT = register("abyssal_component", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> RAW_ENDER_LITHONITE = register("raw_ender_lithonite", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> CRUSHED_ENDER_LITHONITE = register("crushed_ender_lithonite", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> REFINED_ENDER_INGOT = register("refined_ender_ingot", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> ENDER_COMPONENT = register("ender_component", () -> new Item(new Item.Properties()));
    public static final DeferredItem<Item> CREATIVE_ELEMENT = register("creative_element", () -> new Item(new Item.Properties().stacksTo(1).rarity(Rarity.EPIC)));
    public static final DeferredItem<UpgradeModuleItem> UPGRADE_OVERCLOCK = register("upgrade_overclock", () -> new UpgradeModuleItem(new Item.Properties().stacksTo(1), "tooltip.ae2lithography.upgrade_overclock"));
    public static final DeferredItem<UpgradeModuleItem> UPGRADE_PARALLEL = register("upgrade_parallel", () -> new UpgradeModuleItem(new Item.Properties().stacksTo(1), "tooltip.ae2lithography.upgrade_parallel"));
    public static final DeferredItem<UpgradeModuleItem> UPGRADE_EFFICIENCY = register("upgrade_efficiency", () -> new UpgradeModuleItem(new Item.Properties().stacksTo(1), "tooltip.ae2lithography.upgrade_efficiency"));
    public static final DeferredItem<UpgradeModuleItem> UPGRADE_FLUID_SAVER = register("upgrade_fluid_saver", () -> new UpgradeModuleItem(new Item.Properties().stacksTo(1), "tooltip.ae2lithography.upgrade_fluid_saver"));
    public static final DeferredItem<UpgradeModuleItem> UPGRADE_CAPACITY = register("upgrade_capacity", () -> new UpgradeModuleItem(new Item.Properties().stacksTo(1), "tooltip.ae2lithography.upgrade_capacity"));
    public static final DeferredItem<UpgradeModuleItem> UPGRADE_FORTUNE = register("upgrade_fortune", () -> new UpgradeModuleItem(new Item.Properties().stacksTo(1), "tooltip.ae2lithography.upgrade_fortune"));
    public static final DeferredItem<UpgradeModuleItem> UPGRADE_CREATIVE = register("upgrade_creative", () -> new UpgradeModuleItem(new Item.Properties().stacksTo(1), "tooltip.ae2lithography.upgrade_creative"));

    private ModItems() {}

    private static <T extends Item> DeferredItem<T> register(String name, java.util.function.Supplier<T> supplier) {
        DeferredItem<T> item = ITEMS.register(name, supplier);
        ALL.put(name, item);
        return item;
    }

    private static DeferredItem<BoardItem> registerBoard(String name, BoardFamily family, int level) {
        DeferredItem<BoardItem> item = ITEMS.register(name, () -> new BoardItem(new Item.Properties().stacksTo(16), family, level));
        ALL.put(name, item);
        return item;
    }

    public static void register(IEventBus bus) {
        ITEMS.register(bus);
    }

    public static ItemStack stack(String name, int count) {
        DeferredItem<? extends Item> holder = ALL.get(name);
        if (holder == null) {
            holder = ALL.values().stream().filter(h -> h.getId().getPath().equals(name)).findFirst().orElse(null);
        }
        return holder == null ? ItemStack.EMPTY : new ItemStack(holder.get(), count);
    }

    public static Map<String, DeferredItem<? extends Item>> all() { return Collections.unmodifiableMap(ALL); }
}
