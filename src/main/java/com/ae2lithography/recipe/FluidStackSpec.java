package com.ae2lithography.recipe;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.neoforge.fluids.FluidStack;

/** JSON form: {"fluid": "namespace:id", "amount": 500}. */
public record FluidStackSpec(Fluid fluid, int amount) {
    public static final MapCodec<FluidStackSpec> CODEC = RecordCodecBuilder.mapCodec(inst -> inst.group(
            BuiltInRegistries.FLUID.byNameCodec().fieldOf("fluid").forGetter(FluidStackSpec::fluid),
            com.mojang.serialization.Codec.INT.fieldOf("amount").forGetter(FluidStackSpec::amount)
    ).apply(inst, FluidStackSpec::new));

    public static final StreamCodec<RegistryFriendlyByteBuf, FluidStackSpec> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.registry(Registries.FLUID), FluidStackSpec::fluid,
            ByteBufCodecs.VAR_INT, FluidStackSpec::amount,
            FluidStackSpec::new
    );

    public FluidStackSpec {
        amount = Math.max(1, amount);
    }

    public FluidStack stack() {
        return new FluidStack(fluid, amount);
    }
}
