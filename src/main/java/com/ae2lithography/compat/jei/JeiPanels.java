package com.ae2lithography.compat.jei;

import mezz.jei.api.gui.drawable.IDrawable;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;

/**
 * Fixed chassis layout shared by both lithography recipe pages.
 * Slots use JEI's own socket background; this drawable only adds the group frames and captions.
 */
final class JeiPanels {
    static final int WIDTH = 176;
    static final int HEIGHT = 196;
    static final int STEP = 18;

    static final int MACHINE_X = 6;
    static final int MACHINE_Y = 30;
    static final int ITEM_X = 40;
    static final int ITEM_Y = 30;
    static final int ITEM_COLS = 6;
    static final int ITEM_ROWS = 6;
    static final int FLUID_X = 40;
    static final int FLUID_Y = 144;
    static final int FLUID_COLS = 6;
    static final int FLUID_ROWS = 2;
    static final int OUTPUT_X = 150;
    static final int OUTPUT_Y = 30;
    static final int ARROW_X = 126;
    static final int ARROW_Y = 34;

    private static final int EDGE_LIGHT = 0xFFC2C8D0;
    private static final int EDGE_DARK = 0xFF8A9199;
    private static final int LABEL = 0xFF5A6169;
    private static final int FOOTER = 0xFF4A5058;

    private JeiPanels() {}

    private static void group(GuiGraphics g, int x, int y, int w, int h, Component caption) {
        g.fill(x, y, x + w, y + 1, EDGE_LIGHT);
        g.fill(x, y + h - 1, x + w, y + h, EDGE_DARK);
        g.fill(x, y, x + 1, y + h, EDGE_LIGHT);
        g.fill(x + w - 1, y, x + w, y + h, EDGE_DARK);
        Font font = Minecraft.getInstance().font;
        int tw = font.width(caption);
        g.fill(x + 6, y - 3, x + 10 + tw, y + 1, 0xFFE9EBEE);
        g.drawString(font, caption, x + 8, y - 8, LABEL, false);
    }

    static void text(GuiGraphics g, Component text, int x, int y, int color) {
        g.drawString(Minecraft.getInstance().font, text, x, y, color, false);
    }

    static void footer(GuiGraphics g, Component text, int x, int y) {
        text(g, text, x, y, FOOTER);
    }

    static void note(GuiGraphics g, Component text, int x, int y) {
        text(g, text, x, y, LABEL);
    }

    /** Group frames and captions only: thin lines, so they stay harmless wherever JEI layers them. */
    static IDrawable chassis() {
        return new IDrawable() {
            @Override
            public int getWidth() {
                return WIDTH;
            }

            @Override
            public int getHeight() {
                return HEIGHT;
            }

            @Override
            public void draw(GuiGraphics g, int ox, int oy) {
                group(g, ox + 2, oy + 28, 26, 28, Component.translatable("jei.ae2lithography.label.machine"));
                group(g, ox + 36, oy + 28, 108, 108, Component.translatable("jei.ae2lithography.label.items"));
                group(g, ox + 36, oy + 142, 108, 40, Component.translatable("jei.ae2lithography.label.fluids"));
                group(g, ox + 146, oy + 28, 26, 28, Component.translatable("jei.ae2lithography.label.output"));
            }
        };
    }
}
