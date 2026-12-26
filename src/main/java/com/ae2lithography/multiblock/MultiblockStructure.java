package com.ae2lithography.multiblock;

import com.ae2lithography.block.MachineKind;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * A built-in multiblock definition. Offsets are stored for a controller facing
 * north (front = -Z); {@link #rotate(BlockPos, Direction)} maps them onto the
 * placed controller's real facing.
 *
 * <p>The layouts themselves are generated from tools/define_content.py into
 * {@link GeneratedStructures}, so the recipe validator and the game agree on
 * exactly which blocks a machine needs.</p>
 */
public final class MultiblockStructure {

    public record Cell(int x, int y, int z, StructurePart part) {
        public BlockPos offset() {
            return new BlockPos(x, y, z);
        }
    }

    public record Missing(BlockPos pos, StructurePart part) {
        public MutableComponent describe() {
            Component name = part == null
                    ? Component.translatable("message.ae2lithography.structure.controller")
                    : Component.translatable("block.ae2lithography." + part.id());
            return Component.translatable("message.ae2lithography.structure.missing",
                    pos.getX() + ", " + pos.getY() + ", " + pos.getZ(), name);
        }
    }

    public record Validation(List<Missing> missing) {
        public boolean valid() {
            return missing.isEmpty();
        }
    }

    private static final List<MultiblockStructure> ALL = new ArrayList<>();
    private static volatile Map<Block, MultiblockStructure> byBlock;

    private final String id;
    private final MachineKind kind;
    private final int tier;
    private final Block controller;
    private final Map<BlockPos, StructurePart> parts;
    private final int minX, maxX, minZ, maxZ;

    private MultiblockStructure(String id, MachineKind kind, int tier, Block controller,
                                Map<BlockPos, StructurePart> parts) {
        this.id = id;
        this.kind = kind;
        this.tier = tier;
        this.controller = controller;
        this.parts = Collections.unmodifiableMap(new LinkedHashMap<>(parts));
        int x0 = 0, x1 = 0, z0 = 0, z1 = 0;
        for (BlockPos pos : parts.keySet()) {
            x0 = Math.min(x0, pos.getX());
            x1 = Math.max(x1, pos.getX());
            z0 = Math.min(z0, pos.getZ());
            z1 = Math.max(z1, pos.getZ());
        }
        this.minX = x0;
        this.maxX = x1;
        this.minZ = z0;
        this.maxZ = z1;
    }

    /** Called by {@link GeneratedStructures}; a null part marks the controller itself. */
    public static void register(String id, MachineKind kind, int tier, Block controller, Cell... cells) {
        // Normalise every layout so that the controller sits at offset (0,0,0);
        // block entity positions are absolute and validation starts from there.
        BlockPos anchor = null;
        for (Cell cell : cells) {
            if (cell.part() == null) {
                anchor = cell.offset();
                break;
            }
        }
        BlockPos origin = anchor == null ? BlockPos.ZERO : anchor;
        Map<BlockPos, StructurePart> parts = new LinkedHashMap<>();
        for (Cell cell : cells) {
            parts.put(cell.offset().subtract(origin), cell.part());
        }
        ALL.add(new MultiblockStructure(id, kind, tier, controller, parts));
    }

    public String id() {
        return id;
    }

    public MachineKind kind() {
        return kind;
    }

    public int tier() {
        return tier;
    }

    public Block controller() {
        return controller;
    }

    public Map<BlockPos, StructurePart> parts() {
        return parts;
    }

    /** Number of blocks that must be placed (controller included). */
    public int size() {
        return parts.size();
    }

    /** Height of the tower in blocks. */
    public int height() {
        int max = 0;
        for (BlockPos pos : parts.keySet()) {
            max = Math.max(max, pos.getY());
        }
        return max + 1;
    }

    /** Outward normal of a shell cell, in local (north-facing) coordinates. */
    public Direction outward(BlockPos local) {
        if (local.getZ() <= minZ) {
            return Direction.NORTH;
        }
        if (local.getZ() >= maxZ) {
            return Direction.SOUTH;
        }
        if (local.getX() <= minX) {
            return Direction.WEST;
        }
        if (local.getX() >= maxX) {
            return Direction.EAST;
        }
        return Direction.UP;
    }

    /** Rotates a local direction the same way {@link #rotate(BlockPos, Direction)} rotates cells. */
    public static Direction rotate(Direction local, Direction facing) {
        BlockPos p = rotate(new BlockPos(local.getStepX(), 0, local.getStepZ()), facing);
        return Direction.fromDelta(p.getX(), 0, p.getZ()) == null ? Direction.NORTH
                : Direction.fromDelta(p.getX(), 0, p.getZ());
    }

    public static BlockPos rotate(BlockPos offset, Direction facing) {
        int x = offset.getX();
        int y = offset.getY();
        int z = offset.getZ();
        return switch (facing) {
            case EAST -> new BlockPos(-z, y, x);
            case SOUTH -> new BlockPos(-x, y, -z);
            case WEST -> new BlockPos(z, y, -x);
            default -> new BlockPos(x, y, z);
        };
    }

    public Validation validate(Level level, BlockPos origin, Direction facing) {
        List<Missing> missing = new ArrayList<>();
        for (Map.Entry<BlockPos, StructurePart> entry : parts.entrySet()) {
            BlockPos world = origin.offset(rotate(entry.getKey(), facing));
            Block expected = entry.getValue() == null ? controller : entry.getValue().block();
            if (!level.getBlockState(world).is(expected)) {
                missing.add(new Missing(world, entry.getValue()));
            }
        }
        return new Validation(missing);
    }

    public List<BlockPos> portPositions(BlockPos origin, Direction facing) {
        List<BlockPos> ports = new ArrayList<>();
        for (Map.Entry<BlockPos, StructurePart> entry : parts.entrySet()) {
            if (entry.getValue() != null && entry.getValue().isPort()) {
                ports.add(origin.offset(rotate(entry.getKey(), facing)));
            }
        }
        return ports;
    }

    /** All block positions of the structure, controller included. */
    public List<BlockPos> allPositions(BlockPos origin, Direction facing) {
        List<BlockPos> positions = new ArrayList<>();
        for (BlockPos offset : parts.keySet()) {
            positions.add(origin.offset(rotate(offset, facing)));
        }
        return positions;
    }

    public static MultiblockStructure forBlock(Block block) {
        Map<Block, MultiblockStructure> map = byBlock;
        if (map == null) {
            synchronized (MultiblockStructure.class) {
                if (byBlock == null) {
                    GeneratedStructures.install();
                    Map<Block, MultiblockStructure> created = new HashMap<>();
                    for (MultiblockStructure structure : ALL) {
                        created.put(structure.controller, structure);
                    }
                    byBlock = created;
                }
                map = byBlock;
            }
        }
        return map.get(block);
    }

    public static List<MultiblockStructure> all() {
        forBlock(net.minecraft.world.level.block.Blocks.AIR);
        return Collections.unmodifiableList(ALL);
    }
}
