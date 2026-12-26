package com.ae2lithography.item;

import com.ae2lithography.registry.ModItems;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Tier;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.block.Block;

/**
 * Material tier for the lithonite tool set. Extreme mining speed: the pickaxe
 * breaks obsidian (hardness 50) in a single swing, repaired with refined lithonite
 * ingots.
 */
public final class LithoniteTier implements Tier {
    public static final LithoniteTier INSTANCE = new LithoniteTier();

    private LithoniteTier() {}

    @Override
    public int getUses() {
        return 3200;
    }

    @Override
    public float getSpeed() {
        return 256.0F;
    }

    @Override
    public float getAttackDamageBonus() {
        return 5.5F;
    }

    @Override
    public TagKey<Block> getIncorrectBlocksForDrops() {
        return BlockTags.INCORRECT_FOR_NETHERITE_TOOL;
    }

    @Override
    public int getEnchantmentValue() {
        return 20;
    }

    @Override
    public Ingredient getRepairIngredient() {
        return Ingredient.of(ModItems.REFINED_LITHONITE_INGOT.get());
    }
}
