package com.ae2lithography.block;

import net.minecraft.network.chat.Component;

/**
 * Per-face automation mode of a process machine, mirroring Mekanism's side configuration:
 * every one of the six faces can be switched between input, output, both or off.
 */
public enum MachineSide {
    OFF(0, "off"),
    INPUT(1, "input"),
    OUTPUT(2, "output"),
    BOTH(3, "both");

    public final int id;
    private final String key;

    MachineSide(int id, String key) {
        this.id = id;
        this.key = key;
    }

    public static MachineSide byId(int id) {
        for (MachineSide side : values()) {
            if (side.id == id) {
                return side;
            }
        }
        return BOTH;
    }

    public boolean allowsInsert() {
        return this == INPUT || this == BOTH;
    }

    public boolean allowsExtract() {
        return this == OUTPUT || this == BOTH;
    }

    public MachineSide next() {
        return values()[(ordinal() + 1) % values().length];
    }

    public Component label() {
        return Component.translatable("gui.ae2lithography.side." + key);
    }
}
