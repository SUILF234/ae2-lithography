package com.ae2lithography.upgrade;

import java.util.ArrayList;
import java.util.List;

import com.ae2lithography.registry.ModBlocks;

import appeng.api.upgrades.Upgrades;
import net.minecraft.world.level.ItemLike;

/**
 * Teaches AE2 which upgrade cards each machine accepts. Without this the machine's
 * upgrade rail rejects everything, because AE2 validates installs against this table.
 */
public final class UpgradeRegistration {
    private UpgradeRegistration() {
    }

    public static void registerAll() {
        List<ItemLike> machines = new ArrayList<>();
        machines.add(ModBlocks.CHEMICAL_SYNTHESIZER.get());
        machines.add(ModBlocks.PHOTOLITHOGRAPHY_MACHINE.get());
        machines.add(ModBlocks.DUV_PHOTOLITHOGRAPHY_MACHINE.get());
        machines.add(ModBlocks.EUV_PHOTOLITHOGRAPHY_MACHINE.get());
        ModBlocks.STATION_ITEMS.values().forEach(item -> machines.add(item.get()));

        for (ItemLike machine : machines) {
            Upgrades.add(MachineUpgrades.get(MachineUpgrades.AE2_SPEED), machine, 4);
            Upgrades.add(MachineUpgrades.get(MachineUpgrades.AE2_ENERGY), machine, 4);
            Upgrades.add(MachineUpgrades.get(MachineUpgrades.AE2_CAPACITY), machine, 2);
            Upgrades.add(MachineUpgrades.get(MachineUpgrades.AE2_REDSTONE), machine, 1);

            Upgrades.add(MachineUpgrades.get(MachineUpgrades.OVERCLOCK), machine, 2);
            Upgrades.add(MachineUpgrades.get(MachineUpgrades.PARALLEL), machine, 3);
            Upgrades.add(MachineUpgrades.get(MachineUpgrades.EFFICIENCY), machine, 3);
            Upgrades.add(MachineUpgrades.get(MachineUpgrades.FLUID_SAVER), machine, 2);
            Upgrades.add(MachineUpgrades.get(MachineUpgrades.CAPACITY), machine, 2);
            Upgrades.add(MachineUpgrades.get(MachineUpgrades.FORTUNE), machine, 2);
            Upgrades.add(MachineUpgrades.get(MachineUpgrades.CREATIVE), machine, 1);
        }
    }
}
