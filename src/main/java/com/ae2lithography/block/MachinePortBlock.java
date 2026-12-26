package com.ae2lithography.block;

import com.ae2lithography.blockentity.MachinePortBlockEntity;
import com.ae2lithography.multiblock.StructurePart;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.ItemInteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.neoforged.neoforge.fluids.FluidUtil;
import net.minecraft.world.phys.BlockHitResult;
import org.jetbrains.annotations.Nullable;

/** Structural interface block; forwards items/fluids to the formed controller. */
public class MachinePortBlock extends BaseEntityBlock {
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;

    private final PortKind kind;
    private final StructurePart part;

    public MachinePortBlock(PortKind kind, StructurePart part, Properties properties) {
        super(properties);
        this.kind = kind;
        this.part = part;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<net.minecraft.world.level.block.Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        return state.rotate(mirror.getRotation(state.getValue(FACING)));
    }

    public PortKind kind() {
        return kind;
    }

    public StructurePart part() {
        return part;
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return MapCodec.unit(this);
    }

    @Override
    public RenderShape getRenderShape(BlockState state) {
        return RenderShape.MODEL;
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new MachinePortBlockEntity(pos, state);
    }

    @Override
    protected ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos,
                                              Player player, InteractionHand hand, BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof MachinePortBlockEntity port)) {
            return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        if (level.isClientSide) {
            return ItemInteractionResult.sidedSuccess(true);
        }
        var master = port.master();
        if (master == null) {
            player.sendSystemMessage(Component.translatable("message.ae2lithography.port.unlinked")
                    .withStyle(net.minecraft.ChatFormatting.RED));
            return ItemInteractionResult.CONSUME;
        }
        if (kind == PortKind.ITEM_INPUT) {
            int inserted = master.insertInput(stack);
            if (inserted > 0) {
                if (!player.isCreative()) {
                    stack.shrink(inserted);
                }
                master.sendInputFeedback(player, stack, inserted);
            } else {
                player.sendSystemMessage(Component.translatable("message.ae2lithography.port.full")
                        .withStyle(net.minecraft.ChatFormatting.GRAY));
            }
            return ItemInteractionResult.CONSUME;
        }
        if (kind == PortKind.FLUID_INPUT) {
            // use the port's own view: the controller-wide handler would also drain the output
            // tank, letting a bucket siphon finished product out of an input port
            if (FluidUtil.interactWithFluidHandler(player, hand, port.fluidHandler())) {
                return ItemInteractionResult.CONSUME;
            }
            player.sendSystemMessage(Component.translatable("message.ae2lithography.port.needs_fluid")
                    .withStyle(net.minecraft.ChatFormatting.GRAY));
            return ItemInteractionResult.CONSUME;
        }
        if (kind == PortKind.OUTPUT) {
            // output view refuses fill, so pouring a bucket in here is rejected instead of
            // silently topping up the input tanks through the outlet
            if (FluidUtil.interactWithFluidHandler(player, hand, port.fluidHandler())) {
                master.setChanged();
                return ItemInteractionResult.CONSUME;
            }
            return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        if (kind == PortKind.ENERGY_INPUT) {
            player.sendSystemMessage(Component.translatable("message.ae2lithography.port.energy",
                    master.energy().getEnergyStored(), master.energy().getMaxEnergyStored())
                    .withStyle(net.minecraft.ChatFormatting.AQUA));
            return ItemInteractionResult.CONSUME;
        }
        return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide && level.getBlockEntity(pos) instanceof MachinePortBlockEntity port) {
            var master = port.master();
            if (master == null) {
                player.sendSystemMessage(Component.translatable("message.ae2lithography.port.unlinked")
                        .withStyle(net.minecraft.ChatFormatting.RED));
            } else {
                player.sendSystemMessage(Component.translatable("message.ae2lithography.port.linked", Component.translatable("port.ae2lithography." + kind.id()))
                        .withStyle(net.minecraft.ChatFormatting.AQUA));
                if (kind == PortKind.OUTPUT) {
                    if (player.isShiftKeyDown()) {
                        master.extractAllTo(player);
                    } else {
                        master.takeOutputTo(player);
                    }
                }
            }
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
