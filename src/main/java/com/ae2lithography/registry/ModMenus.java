package com.ae2lithography.registry;

import com.ae2lithography.AE2Lithography;
import com.ae2lithography.menu.ProcessMachineMenu;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.inventory.MenuType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.extensions.IMenuTypeExtension;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModMenus {
    public static final DeferredRegister<MenuType<?>> MENUS =
            DeferredRegister.create(Registries.MENU, AE2Lithography.MODID);

    public static final DeferredHolder<MenuType<?>, MenuType<ProcessMachineMenu>> MACHINE =
            MENUS.register("machine", () -> IMenuTypeExtension.create(ProcessMachineMenu::new));

    private ModMenus() {
    }

    public static void register(IEventBus bus) {
        MENUS.register(bus);
    }
}
