package com.ae2lithography.multiblock;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Right-click a lone controller to raise the whole multiblock from the player's
 * inventory. Only cells that are not already correct are placed, so a half
 * finished machine can be completed the same way. Creative players build for
 * free.
 */
public final class AutoBuilder {

    private AutoBuilder() {
    }

    /**
     * @return true when the interaction is handled (success or a printed error),
     *         false when there is nothing this builder can do.
     */
    public static boolean tryBuild(ServerLevel level, BlockPos origin, Direction facing, Block controller, Player player) {
        MultiblockStructure structure = MultiblockStructure.forBlock(controller);
        if (structure == null) {
            return false;
        }

        Map<Block, Integer> need = new LinkedHashMap<>();
        Map<BlockPos, BlockState> plan = new LinkedHashMap<>();
        List<BlockPos> blocked = new ArrayList<>();
        int placed = 0;

        for (Map.Entry<BlockPos, StructurePart> entry : structure.parts().entrySet()) {
            StructurePart part = entry.getValue();
            if (part == null) {
                continue; // the controller itself
            }
            Block target = part.block();
            BlockPos world = origin.offset(MultiblockStructure.rotate(entry.getKey(), facing));
            BlockState existing = level.getBlockState(world);
            if (existing.is(target)) {
                placed++;
                continue;
            }
            if (!existing.isAir() && !existing.canBeReplaced()) {
                blocked.add(world);
                continue;
            }
            plan.put(world, orient(structure, entry.getKey(), part, target, facing));
            need.merge(target, 1, Integer::sum);
        }

        Component machineName = Component.translatable(controller.getDescriptionId());

        if (!blocked.isEmpty()) {
            BlockPos first = blocked.get(0);
            player.sendSystemMessage(Component.translatable("message.ae2lithography.autobuild.blocked",
                            blocked.size(), first.getX() + ", " + first.getY() + ", " + first.getZ())
                    .withStyle(ChatFormatting.RED));
            level.playSound(null, origin, SoundEvents.NOTE_BLOCK_BASS.value(), SoundSource.BLOCKS, 0.7F, 0.6F);
            return true;
        }

        if (plan.isEmpty()) {
            player.sendSystemMessage(Component.translatable("message.ae2lithography.autobuild.complete", machineName)
                    .withStyle(ChatFormatting.YELLOW));
            return true;
        }

        boolean creative = player.hasInfiniteMaterials();
        if (!creative) {
            Inventory inventory = player.getInventory();
            Map<Block, Integer> missing = missingItems(inventory, need);
            if (!missing.isEmpty()) {
                player.sendSystemMessage(Component.translatable("message.ae2lithography.autobuild.missing",
                                joinCounts(missing))
                        .withStyle(ChatFormatting.RED));
                level.playSound(null, origin, SoundEvents.NOTE_BLOCK_BASS.value(), SoundSource.BLOCKS, 0.7F, 0.6F);
                return true;
            }
            for (Map.Entry<Block, Integer> entry : need.entrySet()) {
                consume(inventory, entry.getKey(), entry.getValue());
            }
        }

        int newBlocks = 0;
        for (Map.Entry<BlockPos, BlockState> entry : plan.entrySet()) {
            level.setBlock(entry.getKey(), entry.getValue(), Block.UPDATE_ALL);
            newBlocks++;
        }
        level.playSound(null, origin, SoundEvents.STONE_PLACE, SoundSource.BLOCKS, 0.8F, 1.0F);

        MutableComponent result = Component.translatable(creative
                        ? "message.ae2lithography.autobuild.creative"
                        : "message.ae2lithography.autobuild.success",
                machineName, newBlocks);
        player.sendSystemMessage(result.withStyle(creative ? ChatFormatting.AQUA : ChatFormatting.GREEN));
        return true;
    }

    /** Mirrors {@code alignShell}: casings and optics follow the controller, ports face outwards. */
    private static BlockState orient(MultiblockStructure structure, BlockPos local, StructurePart part, Block block,
                                     Direction facing) {
        BlockState state = block.defaultBlockState();
        if (state.hasProperty(BlockStateProperties.HORIZONTAL_FACING)) {
            Direction wanted = facing;
            if (part.isPort()) {
                Direction outward = MultiblockStructure.rotate(structure.outward(local), facing);
                if (outward.getAxis().isHorizontal()) {
                    wanted = outward;
                }
            }
            state = state.setValue(BlockStateProperties.HORIZONTAL_FACING, wanted);
        }
        return state;
    }

    private static Map<Block, Integer> missingItems(Inventory inventory, Map<Block, Integer> need) {
        Map<Block, Integer> available = new HashMap<>();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            ItemStack stack = inventory.getItem(slot);
            if (stack.isEmpty()) {
                continue;
            }
            Block block = Block.byItem(stack.getItem());
            if (block == Blocks.AIR) {
                continue;
            }
            available.merge(block, stack.getCount(), Integer::sum);
        }
        Map<Block, Integer> missing = new LinkedHashMap<>();
        for (Map.Entry<Block, Integer> entry : need.entrySet()) {
            int have = available.getOrDefault(entry.getKey(), 0);
            if (have < entry.getValue()) {
                missing.put(entry.getKey(), entry.getValue() - have);
            }
        }
        return missing;
    }

    private static void consume(Inventory inventory, Block block, int count) {
        int remaining = count;
        for (int slot = 0; slot < inventory.getContainerSize() && remaining > 0; slot++) {
            ItemStack stack = inventory.getItem(slot);
            if (stack.isEmpty() || Block.byItem(stack.getItem()) != block) {
                continue;
            }
            int take = Math.min(remaining, stack.getCount());
            stack.shrink(take);
            remaining -= take;
        }
    }

    private static Component joinCounts(Map<Block, Integer> counts) {
        MutableComponent text = Component.empty();
        boolean first = true;
        for (Map.Entry<Block, Integer> entry : counts.entrySet()) {
            if (!first) {
                text.append(Component.literal("、"));
            }
            first = false;
            text.append(Component.translatable(entry.getKey().getDescriptionId()))
                    .append(Component.literal(" ×" + entry.getValue()));
        }
        return text;
    }
}
