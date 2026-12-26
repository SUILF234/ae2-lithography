package com.ae2lithography.item;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

import java.util.List;

public class BoardItem extends Item {
    private final BoardFamily family;
    private final int level;

    public BoardItem(Properties properties, BoardFamily family, int level) {
        super(properties);
        this.family = family;
        this.level = level;
    }

    public BoardFamily family() {
        return family;
    }

    public int level() {
        return level;
    }

    public String markName() {
        return switch (level) {
            case 1 -> "Mk.I";
            case 2 -> "Mk.II";
            default -> "Mk.III";
        };
    }

    public double energyFactor() {
        return factorForLevel(level);
    }

    public static double factorForLevel(int level) {
        return switch (level) {
            case 1 -> 0.25D;
            case 2 -> 0.40D;
            case 3 -> 0.55D;
            default -> 1.0D;
        };
    }

    public static int levelFromFactor(double factor) {
        if (Math.abs(factor - 0.25D) < 0.01D) return 1;
        if (Math.abs(factor - 0.40D) < 0.01D) return 2;
        if (Math.abs(factor - 0.55D) < 0.01D) return 3;
        return 0;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("board." + "ae2lithography." + family.id()).withStyle(ChatFormatting.GOLD));
        tooltip.add(Component.translatable("tooltip.ae2lithography.board.energy", String.format("%.2f", energyFactor())).withStyle(ChatFormatting.AQUA));
        String key = switch (level) {
            case 1 -> "tooltip.ae2lithography.upgrade_i";
            case 2 -> "tooltip.ae2lithography.upgrade_ii";
            default -> "tooltip.ae2lithography.upgrade_iii";
        };
        tooltip.add(Component.translatable(key).withStyle(ChatFormatting.GREEN));
        tooltip.add(Component.translatable("tooltip.ae2lithography.board.targets",
                Component.empty().append(joinTargets())).withStyle(ChatFormatting.GRAY));
        tooltip.add(Component.translatable("tooltip.ae2lithography.board.install").withStyle(ChatFormatting.DARK_GRAY));
    }

    private Component joinTargets() {
        List<String> keys = family.targetTranslationKeys();
        var result = Component.empty();
        for (int i = 0; i < keys.size(); i++) {
            if (i > 0) result = result.append(Component.literal(" / "));
            result = result.append(Component.translatable(keys.get(i)));
        }
        return result;
    }
}
