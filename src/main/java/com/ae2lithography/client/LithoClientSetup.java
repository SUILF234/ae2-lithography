package com.ae2lithography.client;

import appeng.client.render.crafting.CraftingMonitorRenderer;
import com.ae2lithography.AE2Lithography;
import com.ae2lithography.registry.ModBlocks;
import com.ae2lithography.registry.ModMenus;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;

/** Client hooks for the lithography crafting CPU. */
@EventBusSubscriber(modid = AE2Lithography.MODID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class LithoClientSetup {
    private LithoClientSetup() {}

    @SubscribeEvent
    public static void registerScreens(RegisterMenuScreensEvent event) {
        event.register(ModMenus.MACHINE.get(), ProcessMachineScreen::new);
    }

    @SubscribeEvent
    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        // Without this the process monitor would have no job readout: AE2 binds its
        // crafting monitor renderer to its own block entity type only.
        event.registerBlockEntityRenderer(ModBlocks.CPU_MONITOR_BE.get(), CraftingMonitorRenderer::new);
    }
}
