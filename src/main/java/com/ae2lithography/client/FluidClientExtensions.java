package com.ae2lithography.client;

import com.ae2lithography.AE2Lithography;
import com.ae2lithography.registry.ModFluids;

import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.extensions.common.IClientFluidTypeExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;

/**
 * Client sprites for every registered process fluid.
 *
 * <p>Without a client extension a fluid type reports no still/flowing texture, so
 * Neoforge's {@code FluidSpriteCache} tries to look a {@code null} sprite up and
 * Sodium throws inside the chunk mesh builder the moment a poured bucket has to be
 * rendered. Registering the vanilla water sprites plus a per-fluid tint keeps the
 * whole catalogue visible and tinted, exactly like the buckets.</p>
 */
@EventBusSubscriber(modid = AE2Lithography.MODID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class FluidClientExtensions {
    private static final ResourceLocation WATER_STILL = ResourceLocation.withDefaultNamespace("block/water_still");
    private static final ResourceLocation WATER_FLOW = ResourceLocation.withDefaultNamespace("block/water_flow");

    private FluidClientExtensions() {}

    @SubscribeEvent
    public static void register(RegisterClientExtensionsEvent event) {
        int count = 0;
        for (ModFluids.Entry entry : ModFluids.all().values()) {
            event.registerFluidType(new TintedWater(entry.color), entry.type.get());
            count++;
        }
        AE2Lithography.LOGGER.info("Client fluid sprites registered for {} process fluids", count);
    }

    /** Vanilla water animation with the fluid's own colour multiplied in. */
    private record TintedWater(int color) implements IClientFluidTypeExtensions {
        @Override
        public ResourceLocation getStillTexture() {
            return WATER_STILL;
        }

        @Override
        public ResourceLocation getFlowingTexture() {
            return WATER_FLOW;
        }

        @Override
        public int getTintColor() {
            return 0xFF000000 | color;
        }
    }
}
