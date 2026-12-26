package com.ae2lithography.block;

import appeng.block.crafting.CraftingMonitorBlock;
import appeng.block.crafting.ICraftingUnitType;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/** Status monitor for the lithography crafting CPU set. */
public class LithoMonitorBlock extends CraftingMonitorBlock {
    public LithoMonitorBlock(ICraftingUnitType type) {
        super(type);
    }

    @Override
    public boolean upgrade(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player,
                           BlockHitResult hit) {
        return false;
    }
}
