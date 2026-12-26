package com.ae2lithography.block;

import appeng.block.crafting.CraftingUnitBlock;
import appeng.block.crafting.ICraftingUnitType;
import com.ae2lithography.item.LithoUnitType;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

import java.util.List;

/** A crafting CPU unit that belongs to the lithography CPU set and keeps its own type. */
public class LithoUnitBlock extends CraftingUnitBlock {
    public LithoUnitBlock(ICraftingUnitType type) {
        super(type);
    }

    @Override
    public boolean upgrade(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player,
                           BlockHitResult hit) {
        // AE2 upgrades swap the block for a vanilla crafting unit, which would silently
        // downgrade the machine. Keep the lithography unit in place.
        return false;
    }

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        if (!(type instanceof LithoUnitType unit)) {
            return;
        }
        switch (unit.kind()) {
            case CORE -> {
                tooltip.add(Component.translatable("tooltip.ae2lithography.cpu.core").withStyle(ChatFormatting.GOLD));
                tooltip.add(Component.translatable("tooltip.ae2lithography.cpu.speed",
                        String.format("%.2f", unit.speedFactor())).withStyle(ChatFormatting.AQUA));
                tooltip.add(Component.translatable("tooltip.ae2lithography.cpu.threads",
                        unit.getAcceleratorThreads()).withStyle(ChatFormatting.AQUA));
                tooltip.add(Component.translatable("tooltip.ae2lithography.cpu.storage",
                        formatBytes(unit.getStorageBytes())).withStyle(ChatFormatting.AQUA));
            }
            case PARALLEL -> {
                tooltip.add(Component.translatable("tooltip.ae2lithography.cpu.parallel").withStyle(ChatFormatting.GOLD));
                tooltip.add(Component.translatable("tooltip.ae2lithography.cpu.threads",
                        unit.getAcceleratorThreads()).withStyle(ChatFormatting.AQUA));
            }
            case MEMORY -> {
                tooltip.add(Component.translatable("tooltip.ae2lithography.cpu.memory").withStyle(ChatFormatting.GOLD));
                tooltip.add(Component.translatable("tooltip.ae2lithography.cpu.storage",
                        formatBytes(unit.getStorageBytes())).withStyle(ChatFormatting.AQUA));
            }
            default -> tooltip.add(Component.translatable("tooltip.ae2lithography.cpu.monitor").withStyle(ChatFormatting.GOLD));
        }
        tooltip.add(Component.translatable("tooltip.ae2lithography.cpu.build").withStyle(ChatFormatting.GRAY));
    }

    /** 65536 -> "64 K", 1048576 -> "1 M". */
    private static String formatBytes(long bytes) {
        if (bytes >= 1024L * 1024L) {
            return (bytes / (1024L * 1024L)) + " M";
        }
        return (bytes / 1024L) + " K";
    }
}
