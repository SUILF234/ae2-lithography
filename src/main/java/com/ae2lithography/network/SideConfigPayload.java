package com.ae2lithography.network;

import com.ae2lithography.AE2Lithography;
import com.ae2lithography.blockentity.ProcessMachineBlockEntity;

import net.minecraft.core.BlockPos;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;

/** Client request to cycle one face of a machine between off / input / output / both. */
public record SideConfigPayload(BlockPos pos, int side, int mode) implements CustomPacketPayload {
    public static final Type<SideConfigPayload> TYPE = new Type<>(AE2Lithography.id("side_config"));

    public static final StreamCodec<RegistryFriendlyByteBuf, SideConfigPayload> STREAM_CODEC = StreamCodec.composite(
            BlockPos.STREAM_CODEC, SideConfigPayload::pos,
            ByteBufCodecs.VAR_INT, SideConfigPayload::side,
            ByteBufCodecs.VAR_INT, SideConfigPayload::mode,
            SideConfigPayload::new);

    @Override
    public Type<SideConfigPayload> type() {
        return TYPE;
    }

    public static void handle(SideConfigPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            if (!(context.player() instanceof ServerPlayer player)) {
                return;
            }
            if (player.level().getBlockEntity(payload.pos()) instanceof ProcessMachineBlockEntity be) {
                if (player.distanceToSqr(payload.pos().getX() + 0.5, payload.pos().getY() + 0.5, payload.pos().getZ() + 0.5) > 64.0) {
                    return;
                }
                if (payload.side() < 0) {
                    be.setAutoEjectEnabled(payload.mode() != 0);
                    return;
                }
                var dirs = net.minecraft.core.Direction.values();
                if (payload.side() >= 0 && payload.side() < dirs.length) {
                    be.setSideMode(dirs[payload.side()], com.ae2lithography.block.MachineSide.byId(payload.mode()));
                }
            }
        });
    }
}
