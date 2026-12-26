package com.ae2lithography.network;

import java.util.ArrayList;
import java.util.List;

import com.ae2lithography.AE2Lithography;
import com.ae2lithography.blockentity.ProcessMachineBlockEntity;
import com.ae2lithography.client.MachineClientCache;

import net.minecraft.core.BlockPos;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.world.level.material.Fluids;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.network.handling.IPayloadContext;

/**
 * Fluids, energy and tank sizes travel on their own packet: vanilla container data slots are
 * encoded as 16 bit shorts, so anything above 32767 FE/mB (for example a full 100000 FE buffer)
 * wrapped around and showed up as a negative number in the GUI.
 */
public record MachineSyncPayload(BlockPos pos, int energy, int energyMax, List<FluidStack> tanks, int[] caps)
        implements CustomPacketPayload {
    public static final Type<MachineSyncPayload> TYPE = new Type<>(AE2Lithography.id("machine_sync"));

    public static final StreamCodec<RegistryFriendlyByteBuf, MachineSyncPayload> STREAM_CODEC = StreamCodec.of(
            (buf, payload) -> {
                buf.writeBlockPos(payload.pos);
                buf.writeVarInt(payload.energy);
                buf.writeVarInt(payload.energyMax);
                buf.writeByte(payload.tanks.size());
                for (FluidStack stack : payload.tanks) {
                    boolean filled = stack != null && !stack.isEmpty();
                    buf.writeBoolean(filled);
                    if (filled) {
                        FluidStack.STREAM_CODEC.encode(buf, stack);
                    }
                }
                int[] caps = payload.caps;
                buf.writeByte(caps.length);
                for (int cap : caps) {
                    buf.writeVarInt(cap);
                }
            },
            buf -> {
                BlockPos pos = buf.readBlockPos();
                int energy = buf.readVarInt();
                int energyMax = buf.readVarInt();
                int count = buf.readByte();
                List<FluidStack> tanks = new ArrayList<>(count);
                for (int i = 0; i < count; i++) {
                    tanks.add(buf.readBoolean() ? FluidStack.STREAM_CODEC.decode(buf) : FluidStack.EMPTY);
                }
                int capCount = buf.readByte();
                int[] caps = new int[capCount];
                for (int i = 0; i < capCount; i++) {
                    caps[i] = buf.readVarInt();
                }
                return new MachineSyncPayload(pos, energy, energyMax, tanks, caps);
            });

    public static MachineSyncPayload of(ProcessMachineBlockEntity be) {
        int tankCount = ProcessMachineBlockEntity.TANK_COUNT + 1;
        List<FluidStack> tanks = new ArrayList<>(tankCount);
        int[] caps = new int[tankCount];
        for (int i = 0; i < ProcessMachineBlockEntity.TANK_COUNT; i++) {
            tanks.add(be.inputTank(i).getFluid().copy());
            caps[i] = be.inputTank(i).getCapacity();
        }
        tanks.add(be.outputTank().getFluid().copy());
        caps[ProcessMachineBlockEntity.TANK_COUNT] = be.outputTank().getCapacity();
        return new MachineSyncPayload(be.getBlockPos(), be.energyStored(), be.energyCapacity(), tanks, caps);
    }

    @Override
    public Type<MachineSyncPayload> type() {
        return TYPE;
    }

    public static void handle(MachineSyncPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> MachineClientCache.put(payload.pos(),
                new MachineClientCache.Snapshot(payload.energy, payload.energyMax, payload.tanks, payload.caps)));
    }

    /** Safe accessor used by the screen: never returns null. */
    public FluidStack tank(int index) {
        if (index < 0 || index >= tanks.size()) {
            return new FluidStack(Fluids.EMPTY, 0);
        }
        return tanks.get(index);
    }
}
