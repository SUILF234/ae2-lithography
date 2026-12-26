package com.ae2lithography.registry;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

import com.ae2lithography.AE2Lithography;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.fluids.BaseFlowingFluid;
import net.neoforged.neoforge.fluids.FluidType;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

public final class ModFluids {
    public static final DeferredRegister<FluidType> FLUID_TYPES = DeferredRegister.create(NeoForgeRegistries.Keys.FLUID_TYPES, AE2Lithography.MODID);
    public static final DeferredRegister<Fluid> FLUIDS = DeferredRegister.create(Registries.FLUID, AE2Lithography.MODID);
    public static final DeferredRegister.Blocks FLUID_BLOCKS = DeferredRegister.createBlocks(AE2Lithography.MODID);
    public static final Map<String, Entry> ALL = new LinkedHashMap<>();

    public static final Entry ULTRAPURE_WATER = make("ultrapure_water", 0x58c8ff, 1100, 1200, 0);
    public static final Entry POSITIVE_PHOTORESIST = make("positive_photoresist", 0xe6702e, 1250, 2600, 0);
    public static final Entry NEGATIVE_PHOTORESIST = make("negative_photoresist", 0xb34ce0, 1250, 2600, 0);
    public static final Entry ARF_PHOTORESIST = make("arf_photoresist", 0xff4f8b, 1200, 1900, 0);
    public static final Entry EUV_PHOTORESIST = make("euv_photoresist", 0x7c4dff, 1180, 1600, 0);
    public static final Entry DEVELOPER = make("developer", 0x39d6c8, 1080, 1100, 0);
    public static final Entry AMMONIA_SOLUTION = make("ammonia_solution", 0x9fc6ea, 980, 900, 0);
    public static final Entry BUFFERED_HF = make("buffered_hf", 0xd7e3e8, 1150, 1300, 0);
    public static final Entry PLASMA_ETCHANT = make("plasma_etchant", 0x8be04e, 140, 160, 2);
    public static final Entry DOPING_GAS = make("doping_gas", 0xe6c84a, 160, 180, 1);
    public static final Entry SILANE_GAS = make("silane_gas", 0xc6d3dc, 130, 150, 0);
    public static final Entry AMMONIA_GAS = make("ammonia_gas", 0xa6d3b0, 110, 140, 0);
    public static final Entry HYDROGEN_GAS = make("hydrogen_gas", 0xe9f7ff, 70, 100, 0);
    public static final Entry ARGON_PURGE = make("argon_purge", 0x9a8cff, 170, 190, 0);
    public static final Entry OXYGEN_GAS = make("oxygen_gas", 0x55b9ff, 160, 180, 0);
    public static final Entry NITROGEN_GAS = make("nitrogen_gas", 0xc2b8ff, 150, 170, 0);
    public static final Entry ELECTROPLATING_COPPER = make("electroplating_copper", 0xd67b2c, 1450, 2400, 0);
    public static final Entry ELECTROPLATING_BARRIER = make("electroplating_barrier", 0x4a657f, 1500, 2600, 0);
    public static final Entry CMP_SLURRY = make("cmp_slurry", 0xb8a06a, 1600, 3500, 0);
    public static final Entry DIELECTRIC_SLURRY = make("dielectric_slurry", 0x8da1b5, 1550, 3300, 0);
    public static final Entry CLEANING_SOLUTION = make("cleaning_solution", 0x61f0d0, 1050, 1000, 0);
    public static final Entry SOLVENT_STRIPPER = make("solvent_stripper", 0xe3a6ff, 1120, 1500, 0);
    public static final Entry IMMERSION_FLUID = make("immersion_fluid", 0x48a7ff, 1350, 1800, 0);
    public static final Entry TOPCOAT_POLYMER = make("topcoat_polymer", 0xaf7ac5, 1180, 2100, 0);
    public static final Entry COPPER_SEED_SOLUTION = make("copper_seed_solution", 0xe58d50, 1280, 1800, 0);
    public static final Entry UNDERLAYER_COAT = make("underlayer_coat", 0x8c6bb1, 1200, 2200, 0);
    public static final Entry TIN_PLASMA = make("tin_plasma", 0xbfd4e6, 90, 120, 8);
    public static final Entry SUPERCRITICAL_CO2 = make("supercritical_co2", 0xd9f2ff, 700, 300, 0);
    public static final Entry TUNGSTEN_SLURRY = make("tungsten_slurry", 0x7b8794, 1650, 3600, 0);
    public static final Entry EUV_RELEASE_AGENT = make("euv_release_agent", 0xe56ad0, 1060, 1300, 0);

    private ModFluids() {}

    private static Entry make(String id, int color, int density, int viscosity, int light) {
        Entry entry = new Entry(id, color, density, viscosity, light);
        ALL.put(id, entry);
        return entry;
    }

    public static void register(IEventBus bus) {
        ALL.values().forEach(Entry::register);
        FLUID_TYPES.register(bus);
        FLUIDS.register(bus);
        FLUID_BLOCKS.register(bus);
    }

    public static Map<String, Entry> all() { return Collections.unmodifiableMap(ALL); }
    public static Entry byId(String id) { return ALL.get(id); }

    public static final class Entry {
        public final String id;
        public final int color;
        public final int density;
        public final int viscosity;
        public final int light;
        public DeferredHolder<FluidType, FluidType> type;
        public DeferredHolder<Fluid, BaseFlowingFluid.Source> still;
        public DeferredHolder<Fluid, BaseFlowingFluid.Flowing> flowing;
        public DeferredBlock<LiquidBlock> block;
        public DeferredItem<Item> bucket;
        public BaseFlowingFluid.Properties properties;

        private Entry(String id, int color, int density, int viscosity, int light) {
            this.id = id;
            this.color = color;
            this.density = density;
            this.viscosity = viscosity;
            this.light = light;
        }

        private void register() {
            ALL.put(id, this);
            type = FLUID_TYPES.register(id, () -> new FluidType(FluidType.Properties.create()
                    .density(density).viscosity(viscosity).temperature(300).lightLevel(light)));
            bucket = ModItems.ITEMS.register(id + "_bucket", () -> new net.minecraft.world.item.BucketItem(still.get(),
                    new Item.Properties().craftRemainder(Items.BUCKET).stacksTo(1)));
            ModItems.ALL.put(id + "_bucket", bucket);
            block = FLUID_BLOCKS.register(id, () -> new LiquidBlock(still.get(),
                    BlockBehaviour.Properties.of().mapColor(MapColor.WATER).replaceable().noCollission()
                            .strength(100.0F).pushReaction(PushReaction.DESTROY).noLootTable().liquid()
                            .sound(net.minecraft.world.level.block.SoundType.EMPTY)) {
                @Override public int getLightEmission(BlockState state, BlockGetter level, BlockPos pos) { return light; }
            });
            still = FLUIDS.register(id, () -> new BaseFlowingFluid.Source(properties));
            flowing = FLUIDS.register(id + "_flowing", () -> new BaseFlowingFluid.Flowing(properties));
            properties = new BaseFlowingFluid.Properties(type::get, still::get, flowing::get)
                    .block(block).bucket(bucket).slopeFindDistance(2).levelDecreasePerBlock(1).tickRate(5);
        }
    }
}
