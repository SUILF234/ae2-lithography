package com.ae2lithography.event;

import com.ae2lithography.registry.ModItems;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

/**
 * Gives every new player the lithography guidebook on first login. The flag is stored
 * on the player's persistent data so it is never handed out twice.
 */
public final class StarterGuideEvents {
    private StarterGuideEvents() {}

    private static final String FLAG = "ae2lithography.guide_given";

    @SubscribeEvent
    public static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        CompoundTag data = player.getPersistentData();
        if (data.getBoolean(FLAG)) {
            return;
        }
        boolean alreadyHas = player.getInventory().contains(new ItemStack(ModItems.LITHOGRAPHY_MANUAL.get()));
        if (!alreadyHas) {
            player.getInventory().add(new ItemStack(ModItems.LITHOGRAPHY_MANUAL.get()));
        }
        data.putBoolean(FLAG, true);
    }
}
