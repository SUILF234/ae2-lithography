package com.ae2lithography.registry;

import com.ae2lithography.AE2Lithography;
import com.ae2lithography.recipe.ChemicalSynthesisRecipe;
import com.ae2lithography.recipe.LithographyRecipe;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.RecipeType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModRecipes {
    public static final DeferredRegister<RecipeType<?>> TYPES = DeferredRegister.create(Registries.RECIPE_TYPE, AE2Lithography.MODID);
    public static final DeferredRegister<RecipeSerializer<?>> SERIALIZERS = DeferredRegister.create(Registries.RECIPE_SERIALIZER, AE2Lithography.MODID);

    public static final DeferredHolder<RecipeType<?>, RecipeType<LithographyRecipe>> LITHOGRAPHY_TYPE = TYPES.register("lithography", () -> new RecipeType<LithographyRecipe>() {
        @Override
        public String toString() {
            return AE2Lithography.MODID + ":lithography";
        }
    });

    public static final DeferredHolder<RecipeType<?>, RecipeType<ChemicalSynthesisRecipe>> CHEMICAL_TYPE = TYPES.register("chemical_synthesis", () -> new RecipeType<ChemicalSynthesisRecipe>() {
        @Override
        public String toString() {
            return AE2Lithography.MODID + ":chemical_synthesis";
        }
    });

    public static final DeferredHolder<RecipeSerializer<?>, LithographySerializer> LITHOGRAPHY_SERIALIZER = SERIALIZERS.register("lithography", LithographySerializer::new);
    public static final DeferredHolder<RecipeSerializer<?>, ChemicalSerializer> CHEMICAL_SERIALIZER = SERIALIZERS.register("chemical_synthesis", ChemicalSerializer::new);

    private ModRecipes() {}

    public static void register(IEventBus bus) {
        TYPES.register(bus);
        SERIALIZERS.register(bus);
    }

    public static final class LithographySerializer implements RecipeSerializer<LithographyRecipe> {
        private static final MapCodec<LithographyRecipe> CODEC = LithographyRecipe.CODEC;
        private static final StreamCodec<RegistryFriendlyByteBuf, LithographyRecipe> STREAM_CODEC = LithographyRecipe.STREAM_CODEC;

        @Override
        public MapCodec<LithographyRecipe> codec() {
            return CODEC;
        }

        @Override
        public StreamCodec<RegistryFriendlyByteBuf, LithographyRecipe> streamCodec() {
            return STREAM_CODEC;
        }
    }

    public static final class ChemicalSerializer implements RecipeSerializer<ChemicalSynthesisRecipe> {
        private static final MapCodec<ChemicalSynthesisRecipe> CODEC = ChemicalSynthesisRecipe.CODEC;
        private static final StreamCodec<RegistryFriendlyByteBuf, ChemicalSynthesisRecipe> STREAM_CODEC = ChemicalSynthesisRecipe.STREAM_CODEC;

        @Override
        public MapCodec<ChemicalSynthesisRecipe> codec() {
            return CODEC;
        }

        @Override
        public StreamCodec<RegistryFriendlyByteBuf, ChemicalSynthesisRecipe> streamCodec() {
            return STREAM_CODEC;
        }
    }
}
