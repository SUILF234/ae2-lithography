package com.ae2lithography.client;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

import net.minecraft.core.BlockPos;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.api.distmarker.OnlyIn;
import net.neoforged.neoforge.fluids.FluidStack;

/** Last machine contents sent by the server for each open GUI. */
@OnlyIn(Dist.CLIENT)
public final class MachineClientCache {
    public record Snapshot(int energy, int energyMax, List<FluidStack> tanks, int[] caps) {
        public static final Snapshot EMPTY = new Snapshot(0, 1, List.of(), new int[0]);
    }

    private static final Map<BlockPos, Snapshot> DATA = new HashMap<>();

    private MachineClientCache() {
    }

    public static void put(BlockPos pos, Snapshot snapshot) {
        DATA.put(pos.immutable(), snapshot);
    }

    public static Snapshot get(BlockPos pos) {
        return pos == null ? Snapshot.EMPTY : DATA.getOrDefault(pos, Snapshot.EMPTY);
    }

    /** Drops the snapshot when a GUI closes, so placed/broken machines never leave stale data behind. */
    public static void remove(BlockPos pos) {
        if (pos != null) {
            DATA.remove(pos);
        }
    }

    public static int energy(BlockPos pos) {
        return get(pos).energy();
    }

    public static int energyMax(BlockPos pos) {
        return Math.max(1, get(pos).energyMax());
    }

    public static int cap(BlockPos pos, int index) {
        int[] caps = get(pos).caps();
        return index >= 0 && index < caps.length ? caps[index] : 1;
    }

    public static List<FluidStack> tanks(BlockPos pos) {
        return get(pos).tanks();
    }
}
