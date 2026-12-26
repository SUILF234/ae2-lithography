package com.ae2lithography.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Viewport pane of a lithography multiblock.
 *
 * <p>A window is part of the white hull and turns with it, but it does not
 * occlude: the optical gallery behind it stays visible and lit, and adjacent
 * panes are joined instead of drawn face to face.</p>
 */
public class WindowBlock extends StructuralBlock {

    public WindowBlock(Properties properties) {
        super(properties);
    }

    @Override
    public boolean skipRendering(BlockState state, BlockState adjacentState, Direction side) {
        return adjacentState.is(this) || super.skipRendering(state, adjacentState, side);
    }

    @Override
    public boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) {
        return true;
    }

    @Override
    public float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) {
        return 1.0F;
    }
}
