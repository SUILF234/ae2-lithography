package com.ae2lithography.event;

import com.ae2lithography.item.BoardItem;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.HashMap;
import java.util.Map;

/** Persistent per-dimension map of BlockPos -> installed board tier (1..3). */
public class LithoUpgrades extends SavedData {
    private static final String DATA_NAME = "ae2lithography_upgrades";
    private static final SavedData.Factory<LithoUpgrades> FACTORY = new SavedData.Factory<>(LithoUpgrades::new, LithoUpgrades::load, null);

    private final Map<Long, Integer> levels = new HashMap<>();

    public LithoUpgrades() {}

    public static LithoUpgrades get(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(FACTORY, DATA_NAME);
    }

    public static LithoUpgrades load(CompoundTag tag, HolderLookup.Provider registries) {
        LithoUpgrades data = new LithoUpgrades();
        ListTag list = tag.getList("Upgrades", Tag.TAG_COMPOUND);
        for (int i = 0; i < list.size(); i++) {
            CompoundTag entry = list.getCompound(i);
            data.levels.put(entry.getLong("Pos"), entry.getInt("Level"));
        }
        return data;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        ListTag list = new ListTag();
        levels.forEach((pos, level) -> {
            if (level <= 0) return;
            CompoundTag entry = new CompoundTag();
            entry.putLong("Pos", pos);
            entry.putInt("Level", level);
            list.add(entry);
        });
        tag.put("Upgrades", list);
        return tag;
    }

    public int getLevel(BlockPos pos) {
        return levels.getOrDefault(pos.asLong(), 0);
    }

    public void setLevel(BlockPos pos, int level) {
        if (level <= 0) {
            levels.remove(pos.asLong());
        } else {
            levels.put(pos.asLong(), level);
        }
        setDirty();
    }

    public void remove(BlockPos pos) {
        if (levels.remove(pos.asLong()) != null) {
            setDirty();
        }
    }

    public static double factorFor(int level) {
        return BoardItem.factorForLevel(level);
    }

    /** Speed multiplier contributed by lithography crafting cores; 1.0 for plain AE2 CPUs. */
    public static double speedFactorOf(appeng.me.cluster.implementations.CraftingCPUCluster cluster) {
        double best = 1.0D;
        java.util.Iterator<appeng.blockentity.crafting.CraftingBlockEntity> it = cluster.getBlockEntities();
        while (it.hasNext()) {
            var be = it.next();
            if (be.getBlockState().getBlock() instanceof appeng.block.crafting.AbstractCraftingUnitBlock<?> unit
                    && unit.type instanceof com.ae2lithography.item.LithoUnitType type) {
                best = Math.max(best, type.speedFactor());
            }
        }
        return best;
    }

    /** Applied by the AE2 mixin; returns 1.0 when no upgrade is present. */
    public static double factorAt(Level level, BlockPos pos) {
        if (!(level instanceof ServerLevel serverLevel)) {
            return 1.0D;
        }
        int lvl = get(serverLevel).getLevel(pos);
        return lvl <= 0 ? 1.0D : factorFor(lvl);
    }
}
