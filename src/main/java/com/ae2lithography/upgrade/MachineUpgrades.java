package com.ae2lithography.upgrade;

import java.util.List;

import com.ae2lithography.registry.ModItems;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/**
 * Static description of the upgrade system: AE2's own cards plus eight modules that ship
 * with this mod. The seven non-creative modules are the crafting ingredients of the
 * creative upgrade, so a fully upgraded machine becomes instant and free.
 */
public final class MachineUpgrades {
    public static final String OVERCLOCK = "upgrade_overclock";
    public static final String PARALLEL = "upgrade_parallel";
    public static final String EFFICIENCY = "upgrade_efficiency";
    public static final String FLUID_SAVER = "upgrade_fluid_saver";
    public static final String CAPACITY = "upgrade_capacity";
    public static final String FORTUNE = "upgrade_fortune";
    public static final String CREATIVE = "upgrade_creative";

    public static final String AE2_SPEED = "ae2:speed_card";
    public static final String AE2_ENERGY = "ae2:energy_card";
    public static final String AE2_CAPACITY = "ae2:capacity_card";
    public static final String AE2_REDSTONE = "ae2:redstone_card";

    public static final List<String> MODULES = List.of(
            OVERCLOCK, PARALLEL, EFFICIENCY, FLUID_SAVER, CAPACITY, FORTUNE, CREATIVE);

    private MachineUpgrades() {
    }

    public static Item get(String id) {
        if (id.startsWith("ae2:")) {
            return BuiltInRegistries.ITEM.get(ResourceLocation.parse(id));
        }
        var holder = ModItems.ALL.get(id);
        return holder == null ? Items.AIR : holder.get();
    }

    public static boolean isCreative(Item item) {
        return item == get(CREATIVE);
    }
}
