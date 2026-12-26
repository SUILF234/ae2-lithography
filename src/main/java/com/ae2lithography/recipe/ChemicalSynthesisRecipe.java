package com.ae2lithography.recipe;

import com.ae2lithography.registry.ModRecipes;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.HolderLookup;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.level.Level;

import java.util.List;

/** Multi-item (+ optional fluids) -> one fluid, processed by the chemical synthesizer. */
public record ChemicalSynthesisRecipe(int tier, int processingTime, int energy,
                                      List<ItemStackSpec> ingredients, List<FluidStackSpec> fluids,
                                      FluidStackSpec result) implements Recipe<SingleRecipeInput> {
    public static final MapCodec<ChemicalSynthesisRecipe> CODEC = RecordCodecBuilder.mapCodec(inst -> inst.group(
            com.mojang.serialization.Codec.INT.fieldOf("tier").forGetter(ChemicalSynthesisRecipe::tier),
            com.mojang.serialization.Codec.INT.fieldOf("processing_time").forGetter(ChemicalSynthesisRecipe::processingTime),
            com.mojang.serialization.Codec.INT.fieldOf("energy").forGetter(ChemicalSynthesisRecipe::energy),
            ItemStackSpec.CODEC.codec().listOf().fieldOf("ingredients").forGetter(ChemicalSynthesisRecipe::ingredients),
            FluidStackSpec.CODEC.codec().listOf().fieldOf("fluids").forGetter(ChemicalSynthesisRecipe::fluids),
            FluidStackSpec.CODEC.fieldOf("result").forGetter(ChemicalSynthesisRecipe::result)
    ).apply(inst, ChemicalSynthesisRecipe::new));

    public static final StreamCodec<RegistryFriendlyByteBuf, ChemicalSynthesisRecipe> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, ChemicalSynthesisRecipe::tier,
            ByteBufCodecs.VAR_INT, ChemicalSynthesisRecipe::processingTime,
            ByteBufCodecs.VAR_INT, ChemicalSynthesisRecipe::energy,
            ItemStackSpec.STREAM_CODEC.apply(ByteBufCodecs.list()), ChemicalSynthesisRecipe::ingredients,
            FluidStackSpec.STREAM_CODEC.apply(ByteBufCodecs.list()), ChemicalSynthesisRecipe::fluids,
            FluidStackSpec.STREAM_CODEC, ChemicalSynthesisRecipe::result,
            ChemicalSynthesisRecipe::new
    );

    @Override
    public boolean matches(SingleRecipeInput input, Level level) {
        return false;
    }

    @Override
    public ItemStack assemble(SingleRecipeInput input, HolderLookup.Provider registries) {
        return ItemStack.EMPTY;
    }

    @Override
    public boolean canCraftInDimensions(int width, int height) {
        return false;
    }

    @Override
    public ItemStack getResultItem(HolderLookup.Provider registries) {
        return ItemStack.EMPTY;
    }

    @Override
    public boolean isSpecial() {
        return true;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return ModRecipes.CHEMICAL_SERIALIZER.get();
    }

    @Override
    public RecipeType<?> getType() {
        return ModRecipes.CHEMICAL_TYPE.get();
    }

    public int energyPerTick() {
        return Math.max(1, (int) Math.ceil((double) energy / Math.max(1, processingTime)));
    }
}
