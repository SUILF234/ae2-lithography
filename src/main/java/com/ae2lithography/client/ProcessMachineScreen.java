package com.ae2lithography.client;

import java.util.List;

import com.ae2lithography.AE2Lithography;
import com.ae2lithography.block.MachineSide;
import com.ae2lithography.menu.ProcessMachineMenu;
import com.ae2lithography.network.SideConfigPayload;

import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Machine GUI. Page one is the processing view, page two mirrors Mekanism's side
 * configuration tab: an isometric cube tinted per face plus one button per face and the
 * four auto-input / output modes.
 */
public class ProcessMachineScreen extends AbstractContainerScreen<ProcessMachineMenu> {
    private static final ResourceLocation TEXTURE = AE2Lithography.id("textures/gui/machine.png");
    private static final int WIDTH = 200;
    private static final int HEIGHT = 244;

    private static final int ENERGY_X = 170;
    private static final int ENERGY_Y = 24;
    private static final int ENERGY_W = 8;
    private static final int ENERGY_H = 52;

    private static final int TANK_X = 16;
    private static final int TANK_Y = 114;
    private static final int TANK_STEP = 14;
    private static final int TANK_W = 8;
    private static final int TANK_H = 32;
    private static final int TANK_COUNT = 7;

    private static final int PROGRESS_X = 148;
    private static final int PROGRESS_Y = 56;
    private static final int PROGRESS_W = 20;
    private static final int PROGRESS_H = 4;

    // face switches of page one
    private static final int SIDE_X = 180;
    private static final int SIDE_Y = 24;
    private static final int SIDE_SIZE = 16;
    private static final int SIDE_STEP = 18;

    // page switch tab sits in the title band
    private static final int TAB_X = 168;
    private static final int TAB_Y = 3;
    private static final int TAB_W = 28;
    private static final int TAB_H = 16;

    // page two: Mekanism style item configuration
    private static final int CFG_LEFT = 6;
    private static final int CFG_TOP = 22;
    private static final int CFG_RIGHT = 196;
    private static final int CFG_BOTTOM = 152;

    private static final int EJECT_X = 16;
    private static final int EJECT_Y = 38;
    private static final int EJECT_W = 168;
    private static final int EJECT_H = 14;

    private static final int GRID_X = 52;
    private static final int GRID_Y = 54;
    private static final int GRID_CELL = 30;
    private static final int GRID_STEP = 32;

    private static final String[] FACE_KEYS = { "down", "up", "north", "south", "west", "east" };

    private static final MachineSide[] MODES = { MachineSide.OFF, MachineSide.INPUT, MachineSide.OUTPUT,
            MachineSide.BOTH };

    private boolean configPage;
    private Direction selectedSide = Direction.UP;

    public ProcessMachineScreen(ProcessMachineMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        this.imageWidth = WIDTH;
        this.imageHeight = HEIGHT;
        this.titleLabelX = 8;
        this.titleLabelY = 7;
        this.inventoryLabelX = 16;
        this.inventoryLabelY = HEIGHT - 96;
    }

    // ------------------------------------------------------------------ background

    @Override
    public void removed() {
        super.removed();
        MachineClientCache.remove(menu.machinePos());
    }

    @Override
    protected void renderBg(GuiGraphics graphics, float partialTick, int mouseX, int mouseY) {
        int x = leftPos;
        int y = topPos;
        graphics.blit(TEXTURE, x, y, 0, 0, WIDTH, HEIGHT);

        if (configPage) {
            drawConfigPage(graphics);
            return;
        }

        int energy = MachineClientCache.energy(menu.machinePos());
        int maxEnergy = MachineClientCache.energyMax(menu.machinePos());
        int energyHeight = (int) Math.round((ENERGY_H - 2) * Math.min(1.0, energy / (double) maxEnergy));
        if (energyHeight > 0) {
            int top = y + ENERGY_Y + 1 + (ENERGY_H - 2 - energyHeight);
            graphics.fill(x + ENERGY_X + 1, top, x + ENERGY_X + ENERGY_W - 1, y + ENERGY_Y + ENERGY_H - 1,
                    0xFF33D6E8);
        }

        int total = menu.data(ProcessMachineMenu.DATA_TOTAL);
        int progress = menu.data(ProcessMachineMenu.DATA_PROGRESS);
        if (total > 0) {
            int filled = (int) Math.round((PROGRESS_W - 2) * Math.min(1.0, progress / (double) total));
            if (filled > 0) {
                graphics.fill(x + PROGRESS_X + 1, y + PROGRESS_Y + 1, x + PROGRESS_X + 1 + filled,
                        y + PROGRESS_Y + PROGRESS_H - 1, 0xFF7FE0A0);
            }
        } else {
            graphics.fill(x + PROGRESS_X + 1, y + PROGRESS_Y + 1, x + PROGRESS_X + PROGRESS_W - 1,
                    y + PROGRESS_Y + PROGRESS_H - 1, 0xFF3A4048);
        }

        List<FluidStack> tanks = MachineClientCache.tanks(menu.machinePos());
        for (int i = 0; i < TANK_COUNT; i++) {
            int tankX = x + TANK_X + i * TANK_STEP;
            int tankY = y + TANK_Y;
            int capacity = Math.max(1, MachineClientCache.cap(menu.machinePos(), i));
            FluidStack stack = i < tanks.size() ? tanks.get(i) : FluidStack.EMPTY;
            int amount = stack.isEmpty() ? 0 : stack.getAmount();
            if (amount > 0 && !stack.isEmpty()) {
                int height = (int) Math.round((TANK_H - 2) * Math.min(1.0, amount / (double) capacity));
                if (height > 0) {
                    int top = tankY + 1 + (TANK_H - 2 - height);
                    int rgb = FluidColors.color(stack.getFluid());
                    graphics.fill(tankX + 1, top, tankX + TANK_W - 1, tankY + TANK_H - 1, 0xC0000000 | rgb);
                    graphics.fill(tankX + 1, top, tankX + TANK_W - 1, top + 1, 0x80FFFFFF);
                }
            }
        }

        for (int i = 0; i < 6; i++) {
            Direction dir = Direction.values()[i];
            int bx = x + SIDE_X;
            int by = y + SIDE_Y + i * SIDE_STEP;
            graphics.fill(bx, by, bx + SIDE_SIZE, by + SIDE_SIZE, 0xFF15171B);
            graphics.fill(bx + 1, by + 1, bx + SIDE_SIZE - 1, by + SIDE_SIZE - 1, modeColor(menu.sideConfig(dir)));
            graphics.fill(bx + 1, by + 1, bx + SIDE_SIZE - 1, by + 2, 0x40FFFFFF);
        }
    }

    /** Mekanism style item configuration page: eject bar on top, 3x3 face grid below. */
    private void drawConfigPage(GuiGraphics graphics) {
        int x = leftPos;
        int y = topPos;

        graphics.fill(x + CFG_LEFT, y + CFG_TOP, x + CFG_RIGHT, y + CFG_BOTTOM, 0xFFC8CCD2);
        graphics.fill(x + CFG_LEFT, y + CFG_TOP, x + CFG_RIGHT, y + CFG_TOP + 1, 0xFF7B828B);
        graphics.fill(x + CFG_LEFT, y + CFG_TOP, x + CFG_LEFT + 1, y + CFG_BOTTOM, 0xFF7B828B);
        graphics.fill(x + CFG_LEFT, y + CFG_BOTTOM - 1, x + CFG_RIGHT, y + CFG_BOTTOM, 0xFF7B828B);
        graphics.fill(x + CFG_RIGHT - 1, y + CFG_TOP, x + CFG_RIGHT, y + CFG_BOTTOM, 0xFF7B828B);

        // dark "eject" strip, the same thing Mekanism puts above its side grid
        graphics.fill(x + EJECT_X, y + EJECT_Y, x + EJECT_X + EJECT_W, y + EJECT_Y + EJECT_H, 0xFF14181D);
        graphics.fill(x + EJECT_X, y + EJECT_Y, x + EJECT_X + EJECT_W, y + EJECT_Y + 1, 0xFF7B828B);
        graphics.fill(x + EJECT_X, y + EJECT_Y + EJECT_H - 1, x + EJECT_X + EJECT_W, y + EJECT_Y + EJECT_H, 0xFF7B828B);

        for (Direction dir : Direction.values()) {
            int[] cell = gridCell(dir);
            int cx = x + cell[0];
            int cy = y + cell[1];
            graphics.fill(cx, cy, cx + GRID_CELL, cy + GRID_CELL, 0xFF3A4048);
            graphics.fill(cx + 1, cy + 1, cx + GRID_CELL - 1, cy + GRID_CELL - 1, modeColor(menu.sideConfig(dir)));
            Component face = Component.translatable("gui.ae2lithography.face." + FACE_KEYS[dir.ordinal()]);
            graphics.drawString(font, face, cx + (GRID_CELL - font.width(face)) / 2, cy + 12, 0xFFFFFFFF, false);
        }
    }

    /** Column/row of a face inside the 3x3 grid, laid out like an unfolded cube. */
    private static int[] gridCell(Direction dir) {
        int col;
        int row;
        switch (dir) {
            case UP -> { col = 1; row = 0; }
            case WEST -> { col = 0; row = 1; }
            case NORTH -> { col = 1; row = 1; }
            case EAST -> { col = 2; row = 1; }
            case SOUTH -> { col = 0; row = 2; }
            default -> { col = 1; row = 2; }
        }
        return new int[] { GRID_X + col * GRID_STEP, GRID_Y + row * GRID_STEP };
    }

    // ------------------------------------------------------------------ foreground

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        if (hoveredSlot != null && hoveredSlot.hasItem()) {
            return;
        }
        int x = leftPos;
        int y = topPos;

        drawTab(graphics);
        if (configPage) {
            renderConfigPage(graphics, mouseX, mouseY);
            return;
        }
        if (isHovering(TAB_X, TAB_Y, TAB_W, TAB_H, mouseX, mouseY)) {
            graphics.renderTooltip(font, List.of(Component.translatable("gui.ae2lithography.config.tab")),
                    java.util.Optional.empty(), mouseX, mouseY);
            return;
        }

        for (int i = 0; i < 6; i++) {
            Direction dir = Direction.values()[i];
            int bx = x + SIDE_X;
            int by = y + SIDE_Y + i * SIDE_STEP;
            Component face = Component.translatable("gui.ae2lithography.face." + FACE_KEYS[i]);
            graphics.drawString(font, face, bx + (SIDE_SIZE - font.width(face)) / 2, by + 4, 0xFFFFFFFF, false);
            if (isHovering(SIDE_X, SIDE_Y + i * SIDE_STEP, SIDE_SIZE, SIDE_SIZE, mouseX, mouseY)) {
                MachineSide mode = menu.sideConfig(dir);
                graphics.renderTooltip(font, List.of(
                        Component.translatable("gui.ae2lithography.face." + FACE_KEYS[i]).withStyle(ChatFormatting.WHITE),
                        mode.label().copy().withStyle(ChatFormatting.GRAY),
                        Component.translatable("gui.ae2lithography.side.hint").withStyle(ChatFormatting.DARK_GRAY)),
                        java.util.Optional.empty(), mouseX, mouseY);
                return;
            }
        }

        List<FluidStack> tanks = MachineClientCache.tanks(menu.machinePos());
        for (int i = 0; i < TANK_COUNT; i++) {
            int tankX = x + TANK_X + i * TANK_STEP;
            int tankY = y + TANK_Y;
            if (!isHovering(TANK_X + i * TANK_STEP, TANK_Y, TANK_W, TANK_H, mouseX, mouseY)) {
                continue;
            }
            int amount = i < tanks.size() && !tanks.get(i).isEmpty() ? tanks.get(i).getAmount() : 0;
            Component name = i < tanks.size() && !tanks.get(i).isEmpty()
                    ? tanks.get(i).getHoverName()
                    : Component.translatable("gui.ae2lithography.tank.empty");
            graphics.renderTooltip(font, List.of(name, Component.literal(amount + " mB").withStyle(ChatFormatting.GRAY)),
                    java.util.Optional.empty(), mouseX, mouseY);
            return;
        }
        if (isHovering(ENERGY_X, ENERGY_Y, ENERGY_W, ENERGY_H, mouseX, mouseY)) {
            graphics.renderTooltip(font, List.of(
                    Component.translatable("gui.ae2lithography.energy"),
                    Component.literal(formatUnits(MachineClientCache.energy(menu.machinePos())) + " / "
                            + formatUnits(MachineClientCache.energyMax(menu.machinePos())) + " FE")
                            .withStyle(ChatFormatting.GRAY)),
                    java.util.Optional.empty(), mouseX, mouseY);
        }
    }

    @Override
    protected void renderLabels(GuiGraphics graphics, int mouseX, int mouseY) {
        if (configPage) {
            // keep the machine name, drop the inventory label that would sit on the hint line
            graphics.drawString(font, title, titleLabelX, titleLabelY, 0xFF2B3037, false);
            return;
        }
        super.renderLabels(graphics, mouseX, mouseY);
    }

    @Override
    protected void renderSlot(GuiGraphics graphics, Slot slot) {
        // the configuration page paints over the processing slots; hide the items too
        if (configPage && slot.y < CFG_BOTTOM) {
            return;
        }
        super.renderSlot(graphics, slot);
    }

    @Override
    protected void renderTooltip(GuiGraphics graphics, int mouseX, int mouseY) {
        if (configPage && hoveredSlot != null && hoveredSlot.y < CFG_BOTTOM) {
            return;
        }
        super.renderTooltip(graphics, mouseX, mouseY);
    }

    private void drawTab(GuiGraphics graphics) {
        int bx = leftPos + TAB_X;
        int by = topPos + TAB_Y;
        graphics.fill(bx, by, bx + TAB_W, by + TAB_H, 0xFF69707A);
        graphics.fill(bx + 1, by + 1, bx + TAB_W - 1, by + TAB_H - 1,
                configPage ? 0xFF2B3037 : 0xFFB3B9C1);
        Component label = Component.translatable(configPage
                ? "gui.ae2lithography.config.back"
                : "gui.ae2lithography.config.tab");
        graphics.drawString(font, label, bx + (TAB_W - font.width(label)) / 2, by + 4,
                configPage ? 0xFFFFFFFF : 0xFF2B3037, false);
    }

    private void renderConfigPage(GuiGraphics graphics, int mouseX, int mouseY) {
        int x = leftPos;
        int y = topPos;

        Component pageTitle = Component.translatable("gui.ae2lithography.config.title");
        graphics.drawString(font, pageTitle, x + (WIDTH - font.width(pageTitle)) / 2, y + 7, 0xFF2B3037, false);

        boolean eject = menu.data(ProcessMachineMenu.DATA_AUTO_EJECT) != 0;
        Component bar = Component.translatable("gui.ae2lithography.config.eject",
                Component.translatable(eject ? "gui.ae2lithography.config.eject.on"
                        : "gui.ae2lithography.config.eject.off"));
        graphics.drawString(font, bar, x + EJECT_X + 6, y + EJECT_Y + 4, 0xFF41E04B, false);

        for (Direction dir : Direction.values()) {
            int[] cell = gridCell(dir);
            if (isHovering(cell[0], cell[1], GRID_CELL, GRID_CELL, mouseX, mouseY)) {
                Component face = Component.translatable("gui.ae2lithography.face." + FACE_KEYS[dir.ordinal()]);
                graphics.renderTooltip(font, List.of(face.copy().withStyle(ChatFormatting.WHITE),
                        menu.sideConfig(dir).label().copy().withStyle(ChatFormatting.GRAY),
                        Component.translatable("gui.ae2lithography.side.hint").withStyle(ChatFormatting.DARK_GRAY)),
                        java.util.Optional.empty(), mouseX, mouseY);
                return;
            }
        }
        if (isHovering(EJECT_X, EJECT_Y, EJECT_W, EJECT_H, mouseX, mouseY)) {
            graphics.renderTooltip(font, List.of(
                    Component.translatable("gui.ae2lithography.config.eject.name").withStyle(ChatFormatting.WHITE),
                    Component.translatable("gui.ae2lithography.config.eject.hint").withStyle(ChatFormatting.GRAY)),
                    java.util.Optional.empty(), mouseX, mouseY);
        }
    }

    // ------------------------------------------------------------------ input

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button != 0) {
            return super.mouseClicked(mouseX, mouseY, button);
        }
        int mx = (int) mouseX - leftPos;
        int my = (int) mouseY - topPos;
        if (mx >= TAB_X && mx < TAB_X + TAB_W && my >= TAB_Y && my < TAB_Y + TAB_H) {
            configPage = !configPage;
            playClick();
            return true;
        }
        if (configPage) {
            if (mx >= EJECT_X && mx < EJECT_X + EJECT_W && my >= EJECT_Y && my < EJECT_Y + EJECT_H) {
                boolean eject = menu.data(ProcessMachineMenu.DATA_AUTO_EJECT) != 0;
                PacketDistributor.sendToServer(new SideConfigPayload(menu.machinePos(), -1, eject ? 0 : 1));
                playClick();
                return true;
            }
            for (Direction dir : Direction.values()) {
                int[] cell = gridCell(dir);
                if (mx >= cell[0] && mx < cell[0] + GRID_CELL && my >= cell[1] && my < cell[1] + GRID_CELL) {
                    apply(dir, menu.sideConfig(dir).next());
                    return true;
                }
            }
            // swallow clicks so the hidden processing slots never receive them
            if (mx >= CFG_LEFT && mx < CFG_RIGHT && my >= CFG_TOP && my < CFG_BOTTOM) {
                return true;
            }
        }
        for (int i = 0; i < 6; i++) {
            int bx = leftPos + SIDE_X;
            int by = topPos + SIDE_Y + i * SIDE_STEP;
            if (mouseX >= bx && mouseX < bx + SIDE_SIZE && mouseY >= by && mouseY < by + SIDE_SIZE) {
                Direction dir = Direction.values()[i];
                apply(dir, menu.sideConfig(dir).next());
                return true;
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    private void apply(Direction dir, MachineSide mode) {
        BlockPos pos = menu.machinePos();
        PacketDistributor.sendToServer(new SideConfigPayload(pos, dir.ordinal(), mode.id));
        selectedSide = dir;
        playClick();
    }

    private void playClick() {
        if (minecraft != null && minecraft.getSoundManager() != null) {
            minecraft.getSoundManager().play(net.minecraft.client.resources.sounds.SimpleSoundInstance.forUI(
                    net.minecraft.sounds.SoundEvents.UI_BUTTON_CLICK, 1.0F));
        }
    }

    /** 100000 FE reads as "100,000 FE" instead of a wall of digits. */
    private static String formatUnits(int value) {
        String digits = Integer.toString(Math.max(0, value));
        StringBuilder out = new StringBuilder();
        for (int i = 0; i < digits.length(); i++) {
            if (i > 0 && (digits.length() - i) % 3 == 0) {
                out.append(',');
            }
            out.append(digits.charAt(i));
        }
        return out.toString();
    }

    private static int modeColor(MachineSide mode) {
        return switch (mode) {
            case OFF -> 0xFF8C1B10;
            case INPUT -> 0xFF2E9E3E;
            case OUTPUT -> 0xFF2C6FA8;
            case BOTH -> 0xFF8E44AD;
        };
    }
}
