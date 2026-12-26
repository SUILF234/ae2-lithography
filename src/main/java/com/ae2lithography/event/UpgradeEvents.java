package com.ae2lithography.event;

import com.ae2lithography.blockentity.ProcessMachineBlockEntity;
import com.ae2lithography.item.BoardFamily;
import com.ae2lithography.item.BoardItem;
import com.ae2lithography.item.CalibratorItem;
import com.ae2lithography.registry.ModBlocks;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.common.util.TriState;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.level.BlockEvent;

public final class UpgradeEvents {
    private UpgradeEvents() {}

    @SubscribeEvent
    public static void onRightClickBlock(PlayerInteractEvent.RightClickBlock event) {
        Player player = event.getEntity();
        ItemStack held = event.getItemStack();
        Level level = event.getLevel();
        BlockPos pos = event.getPos();
        BlockState state = level.getBlockState(pos);

        if (held.getItem() instanceof BoardItem board) {
            BoardFamily targetFamily = BoardFamily.forState(state);
            if (targetFamily == null || targetFamily != board.family()) {
                return;
            }
            event.setCanceled(true);
            event.setUseBlock(TriState.FALSE);
            event.setUseItem(TriState.FALSE);
            if (!(level instanceof ServerLevel server)) {
                return;
            }
            LithoUpgrades data = LithoUpgrades.get(server);
            int current = data.getLevel(pos);
            if (current >= board.level()) {
                player.sendSystemMessage(Component.translatable("board.ae2lithography.too_low").withStyle(ChatFormatting.RED));
                return;
            }
            data.setLevel(pos, board.level());
            LithoEnergy.refreshIdleDraw(server, pos);
            if (!player.getAbilities().instabuild) {
                held.shrink(1);
                if (held.isEmpty()) {
                    player.setItemInHand(event.getHand(), ItemStack.EMPTY);
                }
            }
            player.sendSystemMessage(Component.translatable("board.ae2lithography.upgraded", board.markName(),
                    String.format("%.2f", board.energyFactor())).withStyle(ChatFormatting.GREEN));
            server.playSound(null, pos, SoundEvents.PLAYER_LEVELUP, SoundSource.BLOCKS, 0.7F, 1.4F);
            return;
        }

        if (held.getItem() instanceof CalibratorItem) {
            if (state.is(ModBlocks.CHEMICAL_SYNTHESIZER.get()) || state.is(ModBlocks.PHOTOLITHOGRAPHY_MACHINE.get())
                    || state.is(ModBlocks.DUV_PHOTOLITHOGRAPHY_MACHINE.get()) || state.is(ModBlocks.EUV_PHOTOLITHOGRAPHY_MACHINE.get())) {
                return; // the machine block itself handles the calibrator
            }
            BoardFamily targetFamily = BoardFamily.forState(state);
            if (targetFamily == null) {
                return;
            }
            event.setCanceled(true);
            event.setUseBlock(TriState.FALSE);
            event.setUseItem(TriState.FALSE);
            if (level instanceof ServerLevel server) {
                int lvl = LithoUpgrades.get(server).getLevel(pos);
                if (lvl <= 0) {
                    player.sendSystemMessage(Component.translatable("board.ae2lithography.none").withStyle(ChatFormatting.GRAY));
                } else {
                    String mark = switch (lvl) {
                        case 1 -> "Mk.I";
                        case 2 -> "Mk.II";
                        default -> "Mk.III";
                    };
                    player.sendSystemMessage(Component.translatable("message.ae2lithography.upgrade.info", mark,
                            String.format("%.2f", LithoUpgrades.factorFor(lvl))).withStyle(ChatFormatting.AQUA));
                }
            }
        }
    }

    @SubscribeEvent
    public static void onBlockBreak(BlockEvent.BreakEvent event) {
        if (event.getLevel() instanceof ServerLevel server) {
            LithoUpgrades.get(server).remove(event.getPos());
            LithoEnergy.refreshIdleDraw(server, event.getPos());
        }
    }
}
