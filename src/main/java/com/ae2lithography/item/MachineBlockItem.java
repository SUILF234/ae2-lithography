package com.ae2lithography.item;

import com.ae2lithography.block.MachineKind;
import com.ae2lithography.block.MachineStation;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.block.Block;

import java.util.List;

public class MachineBlockItem extends BlockItem {
    private final MachineKind kind;
    private final int tier;
    private final MachineStation station;

    public MachineBlockItem(Block block, Properties properties, MachineKind kind, int tier) {
        this(block, properties, kind, tier, null);
    }

    public MachineBlockItem(Block block, Properties properties, MachineKind kind, int tier,
                            MachineStation station) {
        super(block, properties);
        this.kind = kind;
        this.tier = tier;
        this.station = station;
    }

    public MachineKind kind() {
        return kind;
    }

    public int tier() {
        return tier;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        if (station != null) {
            tooltip.add(Component.translatable("jei.ae2lithography.station." + station.id())
                    .withStyle(ChatFormatting.AQUA));
            tooltip.add(Component.translatable("tooltip.ae2lithography.station.body")
                    .withStyle(ChatFormatting.GRAY));
            stickHint(tooltip);
            return;
        }
        if (kind == MachineKind.CHEMICAL) {
            tooltip.add(Component.translatable("message.ae2lithography.status.kind.chemical", tier).withStyle(ChatFormatting.GOLD));
        } else {
            tooltip.add(Component.translatable("message.ae2lithography.status.kind.lithography", tier).withStyle(ChatFormatting.GOLD));
            tooltip.add(Component.literal("T" + tier + " · " + (tier == 1 ? "UV 365 nm" : tier == 2 ? "DUV 193 nm" : "EUV 13.5 nm")).withStyle(ChatFormatting.AQUA));
        }
        stickHint(tooltip);
    }

    private void stickHint(List<Component> tooltip) {
        tooltip.add(Component.translatable("message.ae2lithography.manual_hint").withStyle(ChatFormatting.DARK_GRAY));
    }
}
