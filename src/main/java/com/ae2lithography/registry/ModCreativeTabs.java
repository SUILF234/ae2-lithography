package com.ae2lithography.registry;

import com.ae2lithography.AE2Lithography;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModCreativeTabs {
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, AE2Lithography.MODID);

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> MAIN = TABS.register("main", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.ae2lithography"))
            .icon(() -> new ItemStack(ModItems.LITHOGRAPHY_MANUAL.get()))
            .displayItems((parameters, output) -> {
                ModBlocks.blockItems().forEach(holder -> output.accept(holder.get()));
                ModItems.all().values().forEach(holder -> output.accept(holder.get()));
            })
            .build());

    private ModCreativeTabs() {}

    public static void register(IEventBus bus) {
        TABS.register(bus);
    }
}
