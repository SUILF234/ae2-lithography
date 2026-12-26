package com.ae2lithography.client;

import java.util.HashMap;
import java.util.Map;

import net.minecraft.world.level.material.Fluid;

/** Flat colours used to draw fluids in the machine GUI. */
public final class FluidColors {
    private static final Map<Fluid, Integer> COLORS = new HashMap<>();

    static {
        register("ae2lithography:ultrapure_water", 0x58C8FF);
        register("ae2lithography:positive_photoresist", 0xE6702E);
        register("ae2lithography:negative_photoresist", 0xB34CE0);
        register("ae2lithography:arf_photoresist", 0xFF4F8B);
        register("ae2lithography:euv_photoresist", 0x7C4DFF);
        register("ae2lithography:developer", 0x39D6C8);
        register("ae2lithography:ammonia_solution", 0x9FC6EA);
        register("ae2lithography:buffered_hf", 0xD7E3E8);
        register("ae2lithography:plasma_etchant", 0x8BE04E);
        register("ae2lithography:doping_gas", 0xE6C84A);
        register("ae2lithography:silane_gas", 0xC6D3DC);
        register("ae2lithography:ammonia_gas", 0xA6D3B0);
        register("ae2lithography:hydrogen_gas", 0xE9F7FF);
        register("ae2lithography:argon_purge", 0x9A8CFF);
        register("ae2lithography:oxygen_gas", 0x55B9FF);
        register("ae2lithography:nitrogen_gas", 0xC2B8FF);
        register("ae2lithography:electroplating_copper", 0xD67B2C);
        register("ae2lithography:electroplating_barrier", 0x4A657F);
        register("ae2lithography:cmp_slurry", 0xB8A06A);
        register("ae2lithography:dielectric_slurry", 0x8DA1B5);
        register("ae2lithography:cleaning_solution", 0x61F0D0);
        register("ae2lithography:solvent_stripper", 0xE3A6FF);
        register("ae2lithography:immersion_fluid", 0x48A7FF);
        register("ae2lithography:topcoat_polymer", 0xAF7AC5);
        register("ae2lithography:copper_seed_solution", 0xE58D50);
        register("ae2lithography:underlayer_coat", 0x8C6BB1);
        register("ae2lithography:tin_plasma", 0xBFD4E6);
        register("ae2lithography:supercritical_co2", 0xD9F2FF);
        register("ae2lithography:tungsten_slurry", 0x7B8794);
        register("ae2lithography:euv_release_agent", 0xE56AD0);
    }

    private FluidColors() {
    }

    private static void register(String id, int rgb) {
        var fluid = net.minecraft.core.registries.BuiltInRegistries.FLUID.get(
                net.minecraft.resources.ResourceLocation.parse(id));
        COLORS.put(fluid, rgb);
    }

    public static int color(Fluid fluid) {
        Integer rgb = COLORS.get(fluid);
        return rgb == null ? 0x9FB4C8 : rgb;
    }
}