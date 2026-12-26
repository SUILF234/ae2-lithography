package com.ae2lithography.block;

import com.ae2lithography.blockentity.ProcessMachineBlockEntity;
import com.ae2lithography.item.CalibratorItem;
import com.ae2lithography.item.GuideBookItem;
import com.ae2lithography.multiblock.AutoBuilder;
import com.ae2lithography.registry.ModBlocks;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.ItemInteractionResult;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.BlockHitResult;
import net.neoforged.neoforge.fluids.FluidUtil;
import org.jetbrains.annotations.Nullable;

public class ProcessMachineBlock extends BaseEntityBlock {
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final BooleanProperty LIT = BlockStateProperties.LIT;
    public static final BooleanProperty FORMED = BooleanProperty.create("formed");

    private final MachineKind kind;
    private final int tier;
    private final MachineStation station;

    public ProcessMachineBlock(MachineKind kind, int tier, Properties properties) {
        this(kind, tier, null, properties);
    }

    public ProcessMachineBlock(MachineKind kind, int tier, MachineStation station, Properties properties) {
        super(properties);
        this.kind = kind;
        this.tier = tier;
        this.station = station;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(LIT, false)
                .setValue(FORMED, false));
    }

    /** A single-block bench: no shell to build, it works as soon as it is placed. */
    public ProcessMachineBlock(MachineStation station, int tier, Properties properties) {
        this(MachineKind.LITHOGRAPHY, tier, station, properties);
    }

    public MachineKind kind() {
        return kind;
    }

    public int tier() {
        return tier;
    }

    public @Nullable MachineStation station() {
        return station;
    }

    /** True for the 1x1x1 process benches that never need a multiblock shell. */
    public boolean standalone() {
        return station != null;
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return MapCodec.unit(this);
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, LIT, FORMED);
    }

    @Override
    public @Nullable BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
        return standalone() ? state.setValue(FORMED, true) : state;
    }

    @Override
    protected BlockState rotate(BlockState state, net.minecraft.world.level.block.Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }

    @Override
    protected BlockState mirror(BlockState state, net.minecraft.world.level.block.Mirror mirror) {
        return state.setValue(FACING, mirror.mirror(state.getValue(FACING)));
    }

    @Override
    public RenderShape getRenderShape(BlockState state) {
        return RenderShape.MODEL;
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new ProcessMachineBlockEntity(pos, state);
    }

    @Override
    public @Nullable <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        if (level.isClientSide) {
            return null;
        }
        return (lvl, pos, st, be) -> {
            if (be instanceof ProcessMachineBlockEntity machine && lvl instanceof net.minecraft.server.level.ServerLevel serverLevel) {
                ProcessMachineBlockEntity.serverTick(serverLevel, pos, st, machine);
            }
        };
    }

    @Override
    protected ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof ProcessMachineBlockEntity machine)) {
            return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        if (stack.getItem() instanceof GuideBookItem) {
            if (level.isClientSide) {
                com.ae2lithography.client.ClientHooks.openGuideScreen();
            }
            return ItemInteractionResult.sidedSuccess(level.isClientSide);
        }
        if (stack.getItem() instanceof CalibratorItem) {
            if (!level.isClientSide) {
                machine.sendStatus(player);
                if (!machine.formed()) {
                    machine.sendStructureHint(player);
                }
            }
            return ItemInteractionResult.sidedSuccess(level.isClientSide);
        }
        if (machine.standalone()) {
            if (!level.isClientSide) {
                if (!stack.isEmpty() && player.isShiftKeyDown()
                        && FluidUtil.interactWithFluidHandler(player, hand, machine.getFluidHandler())) {
                    return ItemInteractionResult.sidedSuccess(false);
                }
                if (player instanceof net.minecraft.server.level.ServerPlayer serverPlayer) {
                    serverPlayer.openMenu(machine, pos);
                }
            }
            return ItemInteractionResult.sidedSuccess(level.isClientSide);
        }
        if (!machine.formed()) {
            if (!level.isClientSide) {
                if (!(stack.getItem() instanceof BlockItem) && level instanceof net.minecraft.server.level.ServerLevel server
                        && AutoBuilder.tryBuild(server, pos, state.getValue(FACING), this, player)) {
                    machine.markStructureDirty();
                    return ItemInteractionResult.sidedSuccess(false);
                }
                machine.sendStructureHint(player);
            }
            return ItemInteractionResult.sidedSuccess(level.isClientSide);
        }
        // Multiblock controllers have no GUI: inputs and outputs always go through the ports.
        if (level.isClientSide) {
            return ItemInteractionResult.SUCCESS;
        }
        player.sendSystemMessage(Component.translatable("message.ae2lithography.use_ports")
                .withStyle(net.minecraft.ChatFormatting.GRAY));
        return ItemInteractionResult.CONSUME;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof ProcessMachineBlockEntity machine)) {
            return InteractionResult.PASS;
        }
        if (level.isClientSide) {
            if (player.getMainHandItem().getItem() instanceof GuideBookItem) {
                com.ae2lithography.client.ClientHooks.openGuideScreen();
            }
            return InteractionResult.SUCCESS;
        }
        if (player.getMainHandItem().getItem() instanceof GuideBookItem) {
            return InteractionResult.CONSUME;
        }
        if (machine.standalone()) {
            if (player.isShiftKeyDown()) {
                machine.extractAllTo(player);
            } else if (player instanceof net.minecraft.server.level.ServerPlayer serverPlayer) {
                serverPlayer.openMenu(machine, pos);
            }
            return InteractionResult.CONSUME;
        }
        if (!machine.formed()) {
            if (level instanceof net.minecraft.server.level.ServerLevel server
                    && AutoBuilder.tryBuild(server, pos, state.getValue(FACING), this, player)) {
                machine.markStructureDirty();
                return InteractionResult.CONSUME;
            }
            machine.sendStructureHint(player);
            return InteractionResult.CONSUME;
        }
        if (player.isShiftKeyDown()) {
            machine.extractAllTo(player);
        } else {
            // Multiblock controllers have no GUI: inputs and outputs always go through the ports.
            player.sendSystemMessage(Component.translatable("message.ae2lithography.use_ports")
                    .withStyle(net.minecraft.ChatFormatting.GRAY));
        }
        return InteractionResult.CONSUME;
    }

    @Override
    protected void neighborChanged(BlockState state, Level level, BlockPos pos, Block neighborBlock, BlockPos neighborPos, boolean movedByPiston) {
        super.neighborChanged(state, level, pos, neighborBlock, neighborPos, movedByPiston);
        if (!level.isClientSide && level.getBlockEntity(pos) instanceof ProcessMachineBlockEntity machine) {
            machine.markStructureDirty();
        }
    }

    @Override
    public void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean movedByPiston) {
        if (!state.is(newState.getBlock())) {
            if (level.getBlockEntity(pos) instanceof ProcessMachineBlockEntity machine) {
                machine.dropContents(level, pos);
                if (level instanceof net.minecraft.server.level.ServerLevel server) {
                    machine.clearPorts(server);
                }
            }
        }
        super.onRemove(state, level, pos, newState, movedByPiston);
    }
}
