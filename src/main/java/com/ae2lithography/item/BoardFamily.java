package com.ae2lithography.item;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/** The AE2 machine families that accept lithography boards. */
public enum BoardFamily {
    CONTROLLER("controller", "ae2:controller"),
    DRIVE("drive", "ae2:drive", "ae2:chest"),
    CRAFTING("crafting", "ae2:crafting_unit", "ae2:crafting_accelerator", "ae2:crafting_storage_1k",
            "ae2:crafting_storage_4k", "ae2:crafting_storage_16k", "ae2:crafting_storage_64k",
            "ae2:crafting_storage_256k", "ae2:crafting_monitor"),
    PATTERN_PROVIDER("pattern_provider", "ae2:pattern_provider"),
    INTERFACE("interface", "ae2:interface"),
    MOLECULAR_ASSEMBLER("molecular_assembler", "ae2:molecular_assembler"),
    INSCRIBER("inscriber", "ae2:inscriber"),
    CHARGER("charger", "ae2:charger"),
    ENERGY("energy", "ae2:energy_cell", "ae2:dense_energy_cell"),
    IO_PORT("io_port", "ae2:io_port"),
    SPATIAL_IO("spatial_io", "ae2:spatial_io_port"),
    WIRELESS("wireless", "ae2:wireless_access_point", "ae2:wireless_booster"),
    GROWTH_ACCELERATOR("growth_accelerator", "ae2:growth_accelerator"),
    CONDENSER("condenser", "ae2:condenser"),
    CRYSTAL_RESONANCE("crystal_resonance", "ae2:crystal_resonance_generator");

    private final String id;
    private final String[] targetIds;
    private Map<Block, BoardFamily> byBlock;

    BoardFamily(String id, String... targetIds) {
        this.id = id;
        this.targetIds = targetIds;
    }

    public String id() {
        return id;
    }

    public String[] targetIds() {
        return targetIds;
    }

    public static BoardFamily byId(String id) {
        for (BoardFamily family : values()) {
            if (family.id.equals(id)) {
                return family;
            }
        }
        return null;
    }

    private static Map<Block, BoardFamily> BLOCK_LOOKUP;

    private static Map<Block, BoardFamily> lookup() {
        if (BLOCK_LOOKUP == null) {
            Map<Block, BoardFamily> found = new java.util.HashMap<>();
            for (BoardFamily family : values()) {
                for (String targetId : family.targetIds) {
                    Block block = BuiltInRegistries.BLOCK.get(ResourceLocation.parse(targetId));
                    if (block != Blocks.AIR) {
                        found.put(block, family);
                    }
                }
            }
            BLOCK_LOOKUP = found;
        }
        return BLOCK_LOOKUP;
    }

    public static BoardFamily forState(BlockState state) {
        return lookup().get(state.getBlock());
    }

    public List<String> targetTranslationKeys() {
        List<String> keys = new ArrayList<>();
        for (String targetId : targetIds) {
            keys.add(BuiltInRegistries.BLOCK.get(ResourceLocation.parse(targetId)).getDescriptionId());
        }
        return keys;
    }
}
