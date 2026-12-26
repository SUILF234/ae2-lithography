package com.ae2lithography.registry;

import com.ae2lithography.AE2Lithography;
import com.ae2lithography.block.MachineKind;
import com.ae2lithography.block.MachineStation;
import com.ae2lithography.block.MachinePortBlock;
import com.ae2lithography.block.PortKind;
import com.ae2lithography.block.ProcessMachineBlock;
import com.ae2lithography.blockentity.MachinePortBlockEntity;
import com.ae2lithography.blockentity.ProcessMachineBlockEntity;
import com.ae2lithography.multiblock.StructurePart;
import com.ae2lithography.item.LithoUnitType;
import com.ae2lithography.item.MachineBlockItem;
import com.ae2lithography.block.LithoMonitorBlock;
import com.ae2lithography.block.LithoUnitBlock;
import appeng.blockentity.crafting.CraftingBlockEntity;
import appeng.blockentity.crafting.CraftingMonitorBlockEntity;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import com.ae2lithography.block.StructuralBlock;
import com.ae2lithography.block.WindowBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class ModBlocks {
    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(AE2Lithography.MODID);
    public static final DeferredRegister.Items BLOCK_ITEMS = DeferredRegister.createItems(AE2Lithography.MODID);
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES = DeferredRegister.create(net.minecraft.core.registries.Registries.BLOCK_ENTITY_TYPE, AE2Lithography.MODID);

    private static final BlockBehaviour.Properties MACHINE_PROPS = BlockBehaviour.Properties.of()
            .mapColor(MapColor.METAL).strength(5.0F, 6.0F).requiresCorrectToolForDrops()
            .lightLevel(state -> state.hasProperty(ProcessMachineBlock.LIT) && state.getValue(ProcessMachineBlock.LIT) ? 8 : 0);

    private static final BlockBehaviour.Properties CASING_PROPS = BlockBehaviour.Properties.of()
            .mapColor(MapColor.METAL).strength(4.0F, 6.0F).requiresCorrectToolForDrops();

    private static final BlockBehaviour.Properties PART_PROPS = BlockBehaviour.Properties.of()
            .mapColor(MapColor.METAL).strength(4.5F, 8.0F).requiresCorrectToolForDrops();

    private static final BlockBehaviour.Properties OPTIC_PROPS = BlockBehaviour.Properties.of()
            .mapColor(MapColor.METAL).strength(4.5F, 8.0F).requiresCorrectToolForDrops().lightLevel(state -> 8);

    private static final BlockBehaviour.Properties GLASS_PROPS = BlockBehaviour.Properties.of()
            .mapColor(MapColor.SNOW).strength(0.9F).sound(net.minecraft.world.level.block.SoundType.GLASS)
            .noOcclusion().isViewBlocking((state, level, pos) -> false)
            .isSuffocating((state, level, pos) -> false);

    private static final BlockBehaviour.Properties PORT_PROPS = BlockBehaviour.Properties.of()
            .mapColor(MapColor.METAL).strength(4.5F, 8.0F).requiresCorrectToolForDrops().lightLevel(state -> 7);

    private static final BlockBehaviour.Properties ORE_PROPS = BlockBehaviour.Properties.of()
            .mapColor(MapColor.STONE).strength(30.0F, 1200.0F).requiresCorrectToolForDrops();
    private static final BlockBehaviour.Properties DEEPSLATE_ORE_PROPS = BlockBehaviour.Properties.of()
            .mapColor(MapColor.STONE).strength(30.0F, 1200.0F).requiresCorrectToolForDrops();
    private static final BlockBehaviour.Properties NETHER_ORE_PROPS = BlockBehaviour.Properties.of()
            .mapColor(MapColor.STONE).strength(30.0F, 1200.0F).requiresCorrectToolForDrops();

    public static final DeferredBlock<ProcessMachineBlock> CHEMICAL_SYNTHESIZER = BLOCKS.register("chemical_synthesizer",
            () -> new ProcessMachineBlock(MachineKind.CHEMICAL, 1, MACHINE_PROPS));
    public static final DeferredBlock<ProcessMachineBlock> PHOTOLITHOGRAPHY_MACHINE = BLOCKS.register("photolithography_machine",
            () -> new ProcessMachineBlock(MachineKind.LITHOGRAPHY, 1, MACHINE_PROPS));
    public static final DeferredBlock<ProcessMachineBlock> DUV_PHOTOLITHOGRAPHY_MACHINE = BLOCKS.register("duv_photolithography_machine",
            () -> new ProcessMachineBlock(MachineKind.LITHOGRAPHY, 2, MACHINE_PROPS));
    public static final DeferredBlock<ProcessMachineBlock> EUV_PHOTOLITHOGRAPHY_MACHINE = BLOCKS.register("euv_photolithography_machine",
            () -> new ProcessMachineBlock(MachineKind.LITHOGRAPHY, 3, MACHINE_PROPS));

    // ---- single-block process benches: one machine per step of the wafer line ----
    public static final Map<MachineStation, DeferredBlock<ProcessMachineBlock>> STATIONS = new LinkedHashMap<>();
    public static final Map<MachineStation, DeferredItem<MachineBlockItem>> STATION_ITEMS = new LinkedHashMap<>();

    static {
        for (MachineStation station : MachineStation.values()) {
            if (station == MachineStation.LITHO) {
                continue;
            }
            DeferredBlock<ProcessMachineBlock> block = BLOCKS.register(station.id(),
                    () -> new ProcessMachineBlock(station, 3, MACHINE_PROPS));
            STATIONS.put(station, block);
            STATION_ITEMS.put(station, BLOCK_ITEMS.register(station.id(),
                    () -> new MachineBlockItem(block.get(), new Item.Properties(), MachineKind.LITHOGRAPHY, 3, station)));
        }
    }

    public static final DeferredBlock<StructuralBlock> LITHOGRAPHY_CASING = BLOCKS.register("lithography_casing", () -> new StructuralBlock(CASING_PROPS));
    public static final DeferredBlock<StructuralBlock> CLEANROOM_CASING = BLOCKS.register("cleanroom_casing", () -> new StructuralBlock(CASING_PROPS));
    public static final DeferredBlock<StructuralBlock> OPTICAL_TABLE = BLOCKS.register("optical_table", () -> new StructuralBlock(CASING_PROPS));
    public static final DeferredBlock<WindowBlock> OBSERVATION_WINDOW = BLOCKS.register("observation_window", () -> new WindowBlock(GLASS_PROPS));

    public static final DeferredBlock<StructuralBlock> LITHOGRAPHY_FRAME = BLOCKS.register("lithography_frame", () -> new StructuralBlock(PART_PROPS));
    public static final DeferredBlock<MachinePortBlock> WAFER_LOAD_PORT = BLOCKS.register("wafer_load_port",
            () -> new MachinePortBlock(PortKind.ITEM_INPUT, StructurePart.LOAD_PORT, PORT_PROPS));
    public static final DeferredBlock<MachinePortBlock> CHEMICAL_INLET_PORT = BLOCKS.register("chemical_inlet_port",
            () -> new MachinePortBlock(PortKind.FLUID_INPUT, StructurePart.INLET_PORT, PORT_PROPS));
    public static final DeferredBlock<MachinePortBlock> PRODUCT_OUTLET_PORT = BLOCKS.register("product_outlet_port",
            () -> new MachinePortBlock(PortKind.OUTPUT, StructurePart.OUTLET_PORT, PORT_PROPS));
    public static final DeferredBlock<MachinePortBlock> ENERGY_INLET_PORT = BLOCKS.register("energy_inlet_port",
            () -> new MachinePortBlock(PortKind.ENERGY_INPUT, StructurePart.ENERGY_INLET_PORT, PORT_PROPS));
    public static final DeferredBlock<StructuralBlock> REACTION_CHAMBER = BLOCKS.register("reaction_chamber", () -> new StructuralBlock(OPTIC_PROPS));
    public static final DeferredBlock<StructuralBlock> MERCURY_LAMP_MODULE = BLOCKS.register("mercury_lamp_module", () -> new StructuralBlock(OPTIC_PROPS));
    public static final DeferredBlock<StructuralBlock> ILINE_PROJECTION_COLUMN = BLOCKS.register("iline_projection_column", () -> new StructuralBlock(OPTIC_PROPS));
    public static final DeferredBlock<StructuralBlock> RETICLE_STAGE = BLOCKS.register("reticle_stage", () -> new StructuralBlock(OPTIC_PROPS));
    public static final DeferredBlock<StructuralBlock> WAFER_STAGE_UNIT = BLOCKS.register("wafer_stage_unit", () -> new StructuralBlock(OPTIC_PROPS));
    public static final DeferredBlock<StructuralBlock> DUV_EXCIMER_MODULE = BLOCKS.register("duv_excimer_module", () -> new StructuralBlock(OPTIC_PROPS));
    public static final DeferredBlock<StructuralBlock> DUV_PROJECTION_COLUMN = BLOCKS.register("duv_projection_column", () -> new StructuralBlock(OPTIC_PROPS));
    public static final DeferredBlock<StructuralBlock> EUV_SOURCE_VESSEL = BLOCKS.register("euv_source_vessel", () -> new StructuralBlock(OPTIC_PROPS));
    public static final DeferredBlock<StructuralBlock> EUV_COLLECTOR_ASSEMBLY = BLOCKS.register("euv_collector_assembly", () -> new StructuralBlock(OPTIC_PROPS));
    public static final DeferredBlock<StructuralBlock> EUV_PROJECTION_COLUMN = BLOCKS.register("euv_projection_column", () -> new StructuralBlock(OPTIC_PROPS));

    // ---- rare custom ores: overworld stone/deepslate + Nether; drop raw mineral, netherite pick only ----
    public static final DeferredBlock<Block> LITHONITE_ORE = BLOCKS.register("lithonite_ore",
            () -> new Block(ORE_PROPS));
    public static final DeferredBlock<Block> DEEPSLATE_LITHONITE_ORE = BLOCKS.register("deepslate_lithonite_ore",
            () -> new Block(DEEPSLATE_ORE_PROPS));
    public static final DeferredBlock<Block> NETHER_LITHONITE_ORE = BLOCKS.register("nether_lithonite_ore",
            () -> new Block(NETHER_ORE_PROPS));
    public static final DeferredBlock<Block> ABYSSAL_LITHONITE_ORE = BLOCKS.register("abyssal_lithonite_ore",
            () -> new Block(DEEPSLATE_ORE_PROPS));
    public static final DeferredBlock<Block> ENDER_LITHONITE_ORE = BLOCKS.register("ender_lithonite_ore",
            () -> new Block(ORE_PROPS));

    public static final DeferredItem<MachineBlockItem> CHEMICAL_SYNTHESIZER_ITEM = BLOCK_ITEMS.register("chemical_synthesizer",
            () -> new MachineBlockItem(CHEMICAL_SYNTHESIZER.get(), new Item.Properties(), MachineKind.CHEMICAL, 1));
    public static final DeferredItem<MachineBlockItem> PHOTOLITHOGRAPHY_MACHINE_ITEM = BLOCK_ITEMS.register("photolithography_machine",
            () -> new MachineBlockItem(PHOTOLITHOGRAPHY_MACHINE.get(), new Item.Properties(), MachineKind.LITHOGRAPHY, 1));
    public static final DeferredItem<MachineBlockItem> DUV_PHOTOLITHOGRAPHY_MACHINE_ITEM = BLOCK_ITEMS.register("duv_photolithography_machine",
            () -> new MachineBlockItem(DUV_PHOTOLITHOGRAPHY_MACHINE.get(), new Item.Properties(), MachineKind.LITHOGRAPHY, 2));
    public static final DeferredItem<MachineBlockItem> EUV_PHOTOLITHOGRAPHY_MACHINE_ITEM = BLOCK_ITEMS.register("euv_photolithography_machine",
            () -> new MachineBlockItem(EUV_PHOTOLITHOGRAPHY_MACHINE.get(), new Item.Properties(), MachineKind.LITHOGRAPHY, 3));
    public static final DeferredItem<BlockItem> LITHOGRAPHY_CASING_ITEM = BLOCK_ITEMS.register("lithography_casing",
            () -> new BlockItem(LITHOGRAPHY_CASING.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> CLEANROOM_CASING_ITEM = BLOCK_ITEMS.register("cleanroom_casing",
            () -> new BlockItem(CLEANROOM_CASING.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> OPTICAL_TABLE_ITEM = BLOCK_ITEMS.register("optical_table",
            () -> new BlockItem(OPTICAL_TABLE.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> OBSERVATION_WINDOW_ITEM = BLOCK_ITEMS.register("observation_window",
            () -> new BlockItem(OBSERVATION_WINDOW.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> LITHOGRAPHY_FRAME_ITEM = BLOCK_ITEMS.register("lithography_frame",
            () -> new BlockItem(LITHOGRAPHY_FRAME.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> WAFER_LOAD_PORT_ITEM = BLOCK_ITEMS.register("wafer_load_port",
            () -> new BlockItem(WAFER_LOAD_PORT.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> CHEMICAL_INLET_PORT_ITEM = BLOCK_ITEMS.register("chemical_inlet_port",
            () -> new BlockItem(CHEMICAL_INLET_PORT.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> PRODUCT_OUTLET_PORT_ITEM = BLOCK_ITEMS.register("product_outlet_port",
            () -> new BlockItem(PRODUCT_OUTLET_PORT.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> ENERGY_INLET_PORT_ITEM = BLOCK_ITEMS.register("energy_inlet_port",
            () -> new BlockItem(ENERGY_INLET_PORT.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> REACTION_CHAMBER_ITEM = BLOCK_ITEMS.register("reaction_chamber",
            () -> new BlockItem(REACTION_CHAMBER.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> MERCURY_LAMP_MODULE_ITEM = BLOCK_ITEMS.register("mercury_lamp_module",
            () -> new BlockItem(MERCURY_LAMP_MODULE.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> ILINE_PROJECTION_COLUMN_ITEM = BLOCK_ITEMS.register("iline_projection_column",
            () -> new BlockItem(ILINE_PROJECTION_COLUMN.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> RETICLE_STAGE_ITEM = BLOCK_ITEMS.register("reticle_stage",
            () -> new BlockItem(RETICLE_STAGE.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> WAFER_STAGE_UNIT_ITEM = BLOCK_ITEMS.register("wafer_stage_unit",
            () -> new BlockItem(WAFER_STAGE_UNIT.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> DUV_EXCIMER_MODULE_ITEM = BLOCK_ITEMS.register("duv_excimer_module",
            () -> new BlockItem(DUV_EXCIMER_MODULE.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> DUV_PROJECTION_COLUMN_ITEM = BLOCK_ITEMS.register("duv_projection_column",
            () -> new BlockItem(DUV_PROJECTION_COLUMN.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> EUV_SOURCE_VESSEL_ITEM = BLOCK_ITEMS.register("euv_source_vessel",
            () -> new BlockItem(EUV_SOURCE_VESSEL.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> EUV_COLLECTOR_ASSEMBLY_ITEM = BLOCK_ITEMS.register("euv_collector_assembly",
            () -> new BlockItem(EUV_COLLECTOR_ASSEMBLY.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> EUV_PROJECTION_COLUMN_ITEM = BLOCK_ITEMS.register("euv_projection_column",
            () -> new BlockItem(EUV_PROJECTION_COLUMN.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> LITHONITE_ORE_ITEM = BLOCK_ITEMS.register("lithonite_ore",
            () -> new BlockItem(LITHONITE_ORE.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> DEEPSLATE_LITHONITE_ORE_ITEM = BLOCK_ITEMS.register("deepslate_lithonite_ore",
            () -> new BlockItem(DEEPSLATE_LITHONITE_ORE.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> NETHER_LITHONITE_ORE_ITEM = BLOCK_ITEMS.register("nether_lithonite_ore",
            () -> new BlockItem(NETHER_LITHONITE_ORE.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> ABYSSAL_LITHONITE_ORE_ITEM = BLOCK_ITEMS.register("abyssal_lithonite_ore",
            () -> new BlockItem(ABYSSAL_LITHONITE_ORE.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> ENDER_LITHONITE_ORE_ITEM = BLOCK_ITEMS.register("ender_lithonite_ore",
            () -> new BlockItem(ENDER_LITHONITE_ORE.get(), new Item.Properties()));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<ProcessMachineBlockEntity>> MACHINE_BE = BLOCK_ENTITIES.register("machine",
            () -> {
                List<Block> machines = new ArrayList<>(List.of(CHEMICAL_SYNTHESIZER.get(),
                        PHOTOLITHOGRAPHY_MACHINE.get(), DUV_PHOTOLITHOGRAPHY_MACHINE.get(),
                        EUV_PHOTOLITHOGRAPHY_MACHINE.get()));
                STATIONS.values().forEach(b -> machines.add(b.get()));
                return BlockEntityType.Builder.of(ProcessMachineBlockEntity::new,
                        machines.toArray(new Block[0])).build(null);
            });


    // ---- standalone lithography crafting CPU: a self-built upper tier AE2 crafting CPU ----
    public static final LithoUnitType CPU_CORE_1 = new LithoUnitType(LithoUnitType.Kind.CORE, 1, 64 * 1024L, 4);
    public static final DeferredBlock<LithoUnitBlock> LITHOGRAPHY_CPU_CORE_MK1 = BLOCKS.register("lithography_cpu_core_mk1", () -> new LithoUnitBlock(CPU_CORE_1));
    public static final LithoUnitType CPU_CORE_2 = new LithoUnitType(LithoUnitType.Kind.CORE, 2, 256 * 1024L, 8);
    public static final DeferredBlock<LithoUnitBlock> LITHOGRAPHY_CPU_CORE_MK2 = BLOCKS.register("lithography_cpu_core_mk2", () -> new LithoUnitBlock(CPU_CORE_2));
    public static final LithoUnitType CPU_CORE_3 = new LithoUnitType(LithoUnitType.Kind.CORE, 3, 1024 * 1024L, 12);
    public static final DeferredBlock<LithoUnitBlock> LITHOGRAPHY_CPU_CORE_MK3 = BLOCKS.register("lithography_cpu_core_mk3", () -> new LithoUnitBlock(CPU_CORE_3));
    public static final LithoUnitType CPU_PARALLEL_1 = new LithoUnitType(LithoUnitType.Kind.PARALLEL, 1, 1024L, 10);
    public static final DeferredBlock<LithoUnitBlock> LITHOGRAPHY_CPU_PARALLEL_MK1 = BLOCKS.register("lithography_cpu_parallel_mk1", () -> new LithoUnitBlock(CPU_PARALLEL_1));
    public static final LithoUnitType CPU_PARALLEL_2 = new LithoUnitType(LithoUnitType.Kind.PARALLEL, 2, 1024L, 13);
    public static final DeferredBlock<LithoUnitBlock> LITHOGRAPHY_CPU_PARALLEL_MK2 = BLOCKS.register("lithography_cpu_parallel_mk2", () -> new LithoUnitBlock(CPU_PARALLEL_2));
    public static final LithoUnitType CPU_PARALLEL_3 = new LithoUnitType(LithoUnitType.Kind.PARALLEL, 3, 1024L, 16);
    public static final DeferredBlock<LithoUnitBlock> LITHOGRAPHY_CPU_PARALLEL_MK3 = BLOCKS.register("lithography_cpu_parallel_mk3", () -> new LithoUnitBlock(CPU_PARALLEL_3));
    public static final LithoUnitType CPU_MEMORY_1 = new LithoUnitType(LithoUnitType.Kind.MEMORY, 1, 4L * 1024L * 1024L, 0);
    public static final DeferredBlock<LithoUnitBlock> LITHOGRAPHY_CPU_MEMORY_MK1 = BLOCKS.register("lithography_cpu_memory_mk1", () -> new LithoUnitBlock(CPU_MEMORY_1));
    public static final LithoUnitType CPU_MEMORY_2 = new LithoUnitType(LithoUnitType.Kind.MEMORY, 2, 16L * 1024L * 1024L, 0);
    public static final DeferredBlock<LithoUnitBlock> LITHOGRAPHY_CPU_MEMORY_MK2 = BLOCKS.register("lithography_cpu_memory_mk2", () -> new LithoUnitBlock(CPU_MEMORY_2));
    public static final LithoUnitType CPU_MEMORY_3 = new LithoUnitType(LithoUnitType.Kind.MEMORY, 3, 64L * 1024L * 1024L, 0);
    public static final DeferredBlock<LithoUnitBlock> LITHOGRAPHY_CPU_MEMORY_MK3 = BLOCKS.register("lithography_cpu_memory_mk3", () -> new LithoUnitBlock(CPU_MEMORY_3));
    public static final LithoUnitType CPU_MONITOR_TYPE = new LithoUnitType(LithoUnitType.Kind.MONITOR, 0, 0L, 0);
    public static final DeferredBlock<LithoMonitorBlock> CPU_MONITOR = BLOCKS.register("lithography_cpu_monitor", () -> new LithoMonitorBlock(CPU_MONITOR_TYPE));
    public static final DeferredItem<BlockItem> LITHOGRAPHY_CPU_CORE_MK1_ITEM = BLOCK_ITEMS.register("lithography_cpu_core_mk1", () -> new BlockItem(LITHOGRAPHY_CPU_CORE_MK1.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> LITHOGRAPHY_CPU_CORE_MK2_ITEM = BLOCK_ITEMS.register("lithography_cpu_core_mk2", () -> new BlockItem(LITHOGRAPHY_CPU_CORE_MK2.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> LITHOGRAPHY_CPU_CORE_MK3_ITEM = BLOCK_ITEMS.register("lithography_cpu_core_mk3", () -> new BlockItem(LITHOGRAPHY_CPU_CORE_MK3.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> LITHOGRAPHY_CPU_PARALLEL_MK1_ITEM = BLOCK_ITEMS.register("lithography_cpu_parallel_mk1", () -> new BlockItem(LITHOGRAPHY_CPU_PARALLEL_MK1.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> LITHOGRAPHY_CPU_PARALLEL_MK2_ITEM = BLOCK_ITEMS.register("lithography_cpu_parallel_mk2", () -> new BlockItem(LITHOGRAPHY_CPU_PARALLEL_MK2.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> LITHOGRAPHY_CPU_PARALLEL_MK3_ITEM = BLOCK_ITEMS.register("lithography_cpu_parallel_mk3", () -> new BlockItem(LITHOGRAPHY_CPU_PARALLEL_MK3.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> LITHOGRAPHY_CPU_MEMORY_MK1_ITEM = BLOCK_ITEMS.register("lithography_cpu_memory_mk1", () -> new BlockItem(LITHOGRAPHY_CPU_MEMORY_MK1.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> LITHOGRAPHY_CPU_MEMORY_MK2_ITEM = BLOCK_ITEMS.register("lithography_cpu_memory_mk2", () -> new BlockItem(LITHOGRAPHY_CPU_MEMORY_MK2.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> LITHOGRAPHY_CPU_MEMORY_MK3_ITEM = BLOCK_ITEMS.register("lithography_cpu_memory_mk3", () -> new BlockItem(LITHOGRAPHY_CPU_MEMORY_MK3.get(), new Item.Properties()));
    public static final DeferredItem<BlockItem> CPU_MONITOR_ITEM = BLOCK_ITEMS.register("lithography_cpu_monitor", () -> new BlockItem(CPU_MONITOR.get(), new Item.Properties()));

    static {
        CPU_CORE_1.item(LITHOGRAPHY_CPU_CORE_MK1_ITEM);
        CPU_CORE_2.item(LITHOGRAPHY_CPU_CORE_MK2_ITEM);
        CPU_CORE_3.item(LITHOGRAPHY_CPU_CORE_MK3_ITEM);
        CPU_PARALLEL_1.item(LITHOGRAPHY_CPU_PARALLEL_MK1_ITEM);
        CPU_PARALLEL_2.item(LITHOGRAPHY_CPU_PARALLEL_MK2_ITEM);
        CPU_PARALLEL_3.item(LITHOGRAPHY_CPU_PARALLEL_MK3_ITEM);
        CPU_MEMORY_1.item(LITHOGRAPHY_CPU_MEMORY_MK1_ITEM);
        CPU_MEMORY_2.item(LITHOGRAPHY_CPU_MEMORY_MK2_ITEM);
        CPU_MEMORY_3.item(LITHOGRAPHY_CPU_MEMORY_MK3_ITEM);
        CPU_MONITOR_TYPE.item(CPU_MONITOR_ITEM);
    }

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<MachinePortBlockEntity>> PORT_BE = BLOCK_ENTITIES.register("machine_port",
            () -> BlockEntityType.Builder.of(MachinePortBlockEntity::new,
                    WAFER_LOAD_PORT.get(), CHEMICAL_INLET_PORT.get(), PRODUCT_OUTLET_PORT.get(),
                    ENERGY_INLET_PORT.get()).build(null));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<CraftingBlockEntity>> CPU_BE = BLOCK_ENTITIES.register("lithography_cpu",
            () -> BlockEntityType.Builder.of(
                    (pos, state) -> new CraftingBlockEntity(cpuBlockEntityType(), pos, state),
                    LITHOGRAPHY_CPU_CORE_MK1.get(), LITHOGRAPHY_CPU_CORE_MK2.get(), LITHOGRAPHY_CPU_CORE_MK3.get(), LITHOGRAPHY_CPU_PARALLEL_MK1.get(), LITHOGRAPHY_CPU_PARALLEL_MK2.get(), LITHOGRAPHY_CPU_PARALLEL_MK3.get(), LITHOGRAPHY_CPU_MEMORY_MK1.get(), LITHOGRAPHY_CPU_MEMORY_MK2.get(), LITHOGRAPHY_CPU_MEMORY_MK3.get()).build(null));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<CraftingMonitorBlockEntity>> CPU_MONITOR_BE = BLOCK_ENTITIES.register("lithography_cpu_monitor",
            () -> BlockEntityType.Builder.of(
                    (pos, state) -> new CraftingMonitorBlockEntity(cpuMonitorBlockEntityType(), pos, state),
                    CPU_MONITOR.get()).build(null));

    private static BlockEntityType<CraftingBlockEntity> cpuBlockEntityType() {
        return CPU_BE.get();
    }

    private static BlockEntityType<CraftingMonitorBlockEntity> cpuMonitorBlockEntityType() {
        return CPU_MONITOR_BE.get();
    }

    /** CPU unit blocks, bound to one shared block entity type. */
    public static List<LithoUnitBlock> cpuUnitBlocks() {
        return List.of(
                LITHOGRAPHY_CPU_CORE_MK1.get(), LITHOGRAPHY_CPU_CORE_MK2.get(), LITHOGRAPHY_CPU_CORE_MK3.get(),
                LITHOGRAPHY_CPU_PARALLEL_MK1.get(), LITHOGRAPHY_CPU_PARALLEL_MK2.get(), LITHOGRAPHY_CPU_PARALLEL_MK3.get(),
                LITHOGRAPHY_CPU_MEMORY_MK1.get(), LITHOGRAPHY_CPU_MEMORY_MK2.get(), LITHOGRAPHY_CPU_MEMORY_MK3.get());
    }

    /** Monitor blocks, bound to their own block entity type. */
    public static List<LithoMonitorBlock> cpuMonitorBlocks() {
        return List.of(CPU_MONITOR.get());
    }

    private ModBlocks() {}

    public static void register(IEventBus bus) {
        BLOCKS.register(bus);
        BLOCK_ITEMS.register(bus);
        BLOCK_ENTITIES.register(bus);
    }

    public static List<DeferredItem<? extends Item>> blockItems() {
        List<DeferredItem<? extends Item>> list = new ArrayList<>();
        list.add(CHEMICAL_SYNTHESIZER_ITEM);
        list.add(PHOTOLITHOGRAPHY_MACHINE_ITEM);
        list.add(DUV_PHOTOLITHOGRAPHY_MACHINE_ITEM);
        list.add(EUV_PHOTOLITHOGRAPHY_MACHINE_ITEM);
        list.add(LITHOGRAPHY_CASING_ITEM);
        list.add(CLEANROOM_CASING_ITEM);
        list.add(OPTICAL_TABLE_ITEM);
        list.add(OBSERVATION_WINDOW_ITEM);
        list.add(LITHOGRAPHY_FRAME_ITEM);
        list.add(WAFER_LOAD_PORT_ITEM);
        list.add(CHEMICAL_INLET_PORT_ITEM);
        list.add(PRODUCT_OUTLET_PORT_ITEM);
        list.add(ENERGY_INLET_PORT_ITEM);
        list.add(REACTION_CHAMBER_ITEM);
        list.add(MERCURY_LAMP_MODULE_ITEM);
        list.add(ILINE_PROJECTION_COLUMN_ITEM);
        list.add(RETICLE_STAGE_ITEM);
        list.add(WAFER_STAGE_UNIT_ITEM);
        list.add(DUV_EXCIMER_MODULE_ITEM);
        list.add(DUV_PROJECTION_COLUMN_ITEM);
        list.add(EUV_SOURCE_VESSEL_ITEM);
        list.add(EUV_COLLECTOR_ASSEMBLY_ITEM);
        list.add(EUV_PROJECTION_COLUMN_ITEM);
        list.add(LITHONITE_ORE_ITEM);
        list.add(DEEPSLATE_LITHONITE_ORE_ITEM);
        list.add(NETHER_LITHONITE_ORE_ITEM);
        list.add(ABYSSAL_LITHONITE_ORE_ITEM);
        list.add(ENDER_LITHONITE_ORE_ITEM);
        list.add(LITHOGRAPHY_CPU_CORE_MK1_ITEM);
        list.add(LITHOGRAPHY_CPU_CORE_MK2_ITEM);
        list.add(LITHOGRAPHY_CPU_CORE_MK3_ITEM);
        list.add(LITHOGRAPHY_CPU_PARALLEL_MK1_ITEM);
        list.add(LITHOGRAPHY_CPU_PARALLEL_MK2_ITEM);
        list.add(LITHOGRAPHY_CPU_PARALLEL_MK3_ITEM);
        list.add(LITHOGRAPHY_CPU_MEMORY_MK1_ITEM);
        list.add(LITHOGRAPHY_CPU_MEMORY_MK2_ITEM);
        list.add(LITHOGRAPHY_CPU_MEMORY_MK3_ITEM);
        list.add(CPU_MONITOR_ITEM);
        STATION_ITEMS.values().forEach(list::add);
        return Collections.unmodifiableList(list);
    }
}
