package com.ae2lithography.block;

import net.minecraft.util.StringRepresentable;

/** The four external interfaces a lithography multiblock exposes. */
public enum PortKind implements StringRepresentable {
    ITEM_INPUT("item_input"),
    FLUID_INPUT("fluid_input"),
    ENERGY_INPUT("energy_input"),
    OUTPUT("output");

    private final String name;

    PortKind(String name) {
        this.name = name;
    }

    public String id() {
        return name;
    }

    @Override
    public String getSerializedName() {
        return name;
    }
}
