package com.ae2lithography.item;

import com.ae2lithography.blockentity.ProcessMachineBlockEntity;
import com.ae2lithography.event.LithoUpgrades;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;

import java.util.List;

public class CalibratorItem extends Item {
    public CalibratorItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        BlockPos pos = context.getClickedPos();
        if (level.getBlockEntity(pos) instanceof ProcessMachineBlockEntity machine && level instanceof ServerLevel) {
            machine.sendStatus(context.getPlayer());
            return InteractionResult.sidedSuccess(false);
        }
        if (level instanceof ServerLevel server) {
            int lvl = LithoUpgrades.get(server).getLevel(pos);
            if (lvl <= 0) {
                context.getPlayer().sendSystemMessage(Component.translatable("board.ae2lithography.none").withStyle(ChatFormatting.GRAY));
            } else {
                String mark = lvl == 1 ? "Mk.I" : lvl == 2 ? "Mk.II" : "Mk.III";
                context.getPlayer().sendSystemMessage(Component.translatable("message.ae2lithography.upgrade.info", mark,
                        String.format("%.2f", LithoUpgrades.factorFor(lvl))).withStyle(ChatFormatting.AQUA));
            }
            return InteractionResult.sidedSuccess(false);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("tooltip.ae2lithography.calibrator").withStyle(ChatFormatting.GRAY));
    }
}
