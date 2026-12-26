package com.ae2lithography.client;

import net.minecraft.client.Minecraft;

public final class ClientHooks {
    private ClientHooks() {}

    public static void openGuideScreen() {
        Minecraft.getInstance().setScreen(new LithographyGuideScreen());
    }
}
