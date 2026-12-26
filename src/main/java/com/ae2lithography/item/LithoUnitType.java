package com.ae2lithography.item;

import appeng.block.crafting.ICraftingUnitType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

import java.util.function.Supplier;

/**
 * Unit type for the standalone lithography crafting CPU blocks.
 *
 * <p>AE2 caps one accelerator at 16 threads, so the parallel arrays stop at 16 and the
 * extra speed comes from {@link #speedFactor()}, which the CPU cluster applies on top of
 * the co-processor count.</p>
 */
public final class LithoUnitType implements ICraftingUnitType {
    public enum Kind {
        /** Crafting core: base unit that holds the job and adds a speed multiplier. */
        CORE,
        /** Parallel array: co-processing threads. */
        PARALLEL,
        /** Crafting memory: storage bytes. */
        MEMORY,
        /** Status monitor. */
        MONITOR
    }

    private final Kind kind;
    private final int level;
    private final long storageBytes;
    private final int threads;
    private Supplier<? extends Item> item = () -> Items.AIR;

    public LithoUnitType(Kind kind, int level, long storageBytes, int threads) {
        this.kind = kind;
        this.level = level;
        this.storageBytes = storageBytes;
        this.threads = threads;
    }

    public LithoUnitType item(Supplier<? extends Item> supplier) {
        this.item = supplier;
        return this;
    }

    public Kind kind() {
        return kind;
    }

    public int level() {
        return level;
    }

    @Override
    public long getStorageBytes() {
        return storageBytes;
    }

    @Override
    public int getAcceleratorThreads() {
        return threads;
    }

    @Override
    public Item getItemFromType() {
        return item.get();
    }

    /** Extra crafting rounds per tick, applied to the whole CPU cluster. */
    public double speedFactor() {
        if (kind != Kind.CORE) {
            return 1.0D;
        }
        return switch (level) {
            case 1 -> 2.0D;
            case 2 -> 3.0D;
            case 3 -> 4.0D;
            default -> 1.0D;
        };
    }

    public String mark() {
        return switch (level) {
            case 1 -> "Mk.I";
            case 2 -> "Mk.II";
            case 3 -> "Mk.III";
            default -> "-";
        };
    }
}
