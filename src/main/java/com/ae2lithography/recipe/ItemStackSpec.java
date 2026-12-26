package com.ae2lithography.recipe;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** JSON form: {"item": "namespace:id", "count": 2}. */
public record ItemStackSpec(Item item, int count) {
    public static final MapCodec<ItemStackSpec> CODEC = RecordCodecBuilder.mapCodec(inst -> inst.group(
            BuiltInRegistries.ITEM.byNameCodec().fieldOf("item").forGetter(ItemStackSpec::item),
            Codec.INT.optionalFieldOf("count", 1).forGetter(ItemStackSpec::count)
    ).apply(inst, ItemStackSpec::new));

    public static final StreamCodec<RegistryFriendlyByteBuf, ItemStackSpec> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.registry(Registries.ITEM), ItemStackSpec::item,
            ByteBufCodecs.VAR_INT, ItemStackSpec::count,
            ItemStackSpec::new
    );

    public ItemStackSpec {
        count = Math.max(1, count);
    }

    public ItemStack stack() {
        return new ItemStack(item, count);
    }
}
