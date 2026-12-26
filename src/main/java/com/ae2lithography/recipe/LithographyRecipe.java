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

/** Multi-item + multi-fluid -> one item, processed by the photolithography machines. */
public record LithographyRecipe(String station, int tier, int processingTime, int energy,
                                List<ItemStackSpec> ingredients, List<FluidStackSpec> fluids,
                                ItemStackSpec result) implements Recipe<SingleRecipeInput> {
    public static final MapCodec<LithographyRecipe> CODEC = RecordCodecBuilder.mapCodec(inst -> inst.group(
            com.mojang.serialization.Codec.STRING.optionalFieldOf("station", "").forGetter(LithographyRecipe::station),
            com.mojang.serialization.Codec.INT.fieldOf("tier").forGetter(LithographyRecipe::tier),
            com.mojang.serialization.Codec.INT.fieldOf("processing_time").forGetter(LithographyRecipe::processingTime),
            com.mojang.serialization.Codec.INT.fieldOf("energy").forGetter(LithographyRecipe::energy),
            ItemStackSpec.CODEC.codec().listOf().fieldOf("ingredients").forGetter(LithographyRecipe::ingredients),
            FluidStackSpec.CODEC.codec().listOf().fieldOf("fluids").forGetter(LithographyRecipe::fluids),
            ItemStackSpec.CODEC.fieldOf("result").forGetter(LithographyRecipe::result)
    ).apply(inst, LithographyRecipe::new));

    private static final StreamCodec<RegistryFriendlyByteBuf, List<ItemStackSpec>> ITEM_LIST =
            ItemStackSpec.STREAM_CODEC.apply(ByteBufCodecs.list());
    private static final StreamCodec<RegistryFriendlyByteBuf, List<FluidStackSpec>> FLUID_LIST =
            FluidStackSpec.STREAM_CODEC.apply(ByteBufCodecs.list());

    public static final StreamCodec<RegistryFriendlyByteBuf, LithographyRecipe> STREAM_CODEC = StreamCodec.of(
            (buf, recipe) -> {
                buf.writeUtf(recipe.station());
                buf.writeVarInt(recipe.tier());
                buf.writeVarInt(recipe.processingTime());
                buf.writeVarInt(recipe.energy());
                ITEM_LIST.encode(buf, recipe.ingredients());
                FLUID_LIST.encode(buf, recipe.fluids());
                ItemStackSpec.STREAM_CODEC.encode(buf, recipe.result());
            },
            buf -> new LithographyRecipe(buf.readUtf(), buf.readVarInt(), buf.readVarInt(), buf.readVarInt(),
                    ITEM_LIST.decode(buf), FLUID_LIST.decode(buf), ItemStackSpec.STREAM_CODEC.decode(buf)));

    @Override
    public boolean matches(SingleRecipeInput input, Level level) {
        return false;
    }

    @Override
    public ItemStack assemble(SingleRecipeInput input, HolderLookup.Provider registries) {
        return result.stack();
    }

    @Override
    public boolean canCraftInDimensions(int width, int height) {
        return false;
    }

    @Override
    public ItemStack getResultItem(HolderLookup.Provider registries) {
        return result.stack();
    }

    @Override
    public boolean isSpecial() {
        return true;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return ModRecipes.LITHOGRAPHY_SERIALIZER.get();
    }

    @Override
    public RecipeType<?> getType() {
        return ModRecipes.LITHOGRAPHY_TYPE.get();
    }

    public int energyPerTick() {
        return Math.max(1, (int) Math.ceil((double) energy / Math.max(1, processingTime)));
    }
}
