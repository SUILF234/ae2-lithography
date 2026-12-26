package com.ae2lithography.client;

import com.ae2lithography.recipe.ChemicalSynthesisRecipe;
import com.ae2lithography.recipe.FluidStackSpec;
import com.ae2lithography.recipe.ItemStackSpec;
import com.ae2lithography.recipe.LithographyRecipe;
import com.ae2lithography.registry.ModFluids;
import com.ae2lithography.registry.ModRecipes;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.fluids.FluidStack;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** Recipe book screen: reads synced recipes directly from the client recipe manager. */
public class LithographyGuideScreen extends Screen {
    private static final int PANEL_W = 350;
    private static final int PANEL_H = 238;

    private record RecipePage(boolean chemical, int tier, int time, int energy,
                              List<ItemStackSpec> items, List<FluidStackSpec> fluids,
                              ItemStackSpec resultItem, FluidStackSpec resultFluid, String infoKey) {}

    /** One node of the objective crafting tree shown on the first guide page. */
    private record TreeNode(String itemId, int depth, String branch, String labelKey) {}

    private static final List<TreeNode> OBJECTIVE_TREE = List.of(
            new TreeNode("creative_element", 0, "", ""),
            new TreeNode("controller_board_mk3", 1, "├─", "screen.ae2lithography.tree.boards"),
            new TreeNode("logic_die", 2, "│  └─", "screen.ae2lithography.tree.boards_child"),
            new TreeNode("upgrade_creative", 1, "├─", ""),
            new TreeNode(null, 2, "│  └─", "screen.ae2lithography.tree.upgrade_child"),
            new TreeNode("lithography_cpu_parallel_mk3", 1, "├─", "screen.ae2lithography.tree.arrays"),
            new TreeNode(null, 2, "│  └─", "screen.ae2lithography.tree.arrays_child"),
            new TreeNode("accelerator_die", 1, "├─", "screen.ae2lithography.tree.dies"),
            new TreeNode(null, 2, "│  └─", "screen.ae2lithography.tree.dies_child"),
            new TreeNode("lithonite_component", 1, "├─", "screen.ae2lithography.tree.components"),
            new TreeNode(null, 2, "│  └─", "screen.ae2lithography.tree.components_child"),
            new TreeNode("hdi_pcb", 1, "└─", "screen.ae2lithography.tree.pcb"),
            new TreeNode(null, 2, "   └─", "screen.ae2lithography.tree.pcb_child"));

    private final List<RecipePage> pages = new ArrayList<>();
    private int page;
    private Button prevButton;
    private Button nextButton;

    public LithographyGuideScreen() {
        super(Component.translatable("screen.ae2lithography.title"));
        buildPages();
    }

    private void buildPages() {
        pages.clear();
        // Objective roadmap first, then the standalone crafting CPU intro.
        pages.add(new RecipePage(false, 0, 0, 0, List.of(), List.of(), null, null,
                "screen.ae2lithography.objective"));
        pages.add(new RecipePage(false, 0, 0, 0, List.of(), List.of(), null, null,
                "screen.ae2lithography.cpu_intro"));
        Level level = Minecraft.getInstance().level;
        if (level == null) {
            return;
        }
        List<RecipeHolder<LithographyRecipe>> litho = new ArrayList<>(level.getRecipeManager().getAllRecipesFor(ModRecipes.LITHOGRAPHY_TYPE.get()));
        litho.sort(Comparator.comparingInt((RecipeHolder<LithographyRecipe> h) -> h.value().tier()).thenComparing(h -> h.id().toString()));
        for (RecipeHolder<LithographyRecipe> holder : litho) {
            LithographyRecipe r = holder.value();
            pages.add(new RecipePage(false, r.tier(), r.processingTime(), r.energy(), r.ingredients(), r.fluids(), r.result(), null, null));
        }
        List<RecipeHolder<ChemicalSynthesisRecipe>> chem = new ArrayList<>(level.getRecipeManager().getAllRecipesFor(ModRecipes.CHEMICAL_TYPE.get()));
        chem.sort(Comparator.comparing(h -> h.id().toString()));
        for (RecipeHolder<ChemicalSynthesisRecipe> holder : chem) {
            ChemicalSynthesisRecipe r = holder.value();
            pages.add(new RecipePage(true, r.tier(), r.processingTime(), r.energy(), r.ingredients(), r.fluids(), null, r.result(), null));
        }
        if (page >= pages.size()) {
            page = Math.max(0, pages.size() - 1);
        }
    }

    @Override
    protected void init() {
        super.init();
        int cx = this.width / 2;
        int top = Math.max(0, (this.height - PANEL_H) / 2);
        int by = top + PANEL_H - 26;
        this.prevButton = this.addRenderableWidget(Button.builder(Component.translatable("screen.ae2lithography.prev"), b -> {
            if (page > 0) {
                page--;
                updateButtons();
            }
        }).bounds(cx - 150, by, 70, 20).build());
        this.nextButton = this.addRenderableWidget(Button.builder(Component.translatable("screen.ae2lithography.next"), b -> {
            if (page < pages.size() - 1) {
                page++;
                updateButtons();
            }
        }).bounds(cx + 80, by, 70, 20).build());
        this.addRenderableWidget(Button.builder(Component.translatable("screen.ae2lithography.close"), b -> this.onClose())
                .bounds(cx - 35, by, 70, 20).build());
        updateButtons();
    }

    private void updateButtons() {
        if (prevButton != null) prevButton.active = page > 0;
        if (nextButton != null) nextButton.active = page < pages.size() - 1;
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double scrollX, double scrollY) {
        if (scrollY > 0 && page > 0) {
            page--;
            updateButtons();
            return true;
        } else if (scrollY < 0 && page < pages.size() - 1) {
            page++;
            updateButtons();
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, scrollX, scrollY);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (keyCode == GLFW.GLFW_KEY_LEFT && page > 0) {
            page--;
            updateButtons();
            return true;
        }
        if (keyCode == GLFW.GLFW_KEY_RIGHT && page < pages.size() - 1) {
            page++;
            updateButtons();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public void renderBackground(GuiGraphics gg, int mouseX, int mouseY, float partialTick) {
        super.renderBackground(gg, mouseX, mouseY, partialTick);
        int left = (this.width - PANEL_W) / 2;
        int top = Math.max(0, (this.height - PANEL_H) / 2);

        gg.fill(left + 3, top + 3, left + PANEL_W + 3, top + PANEL_H + 3, 0x70000000);
        gg.fill(left, top, left + PANEL_W, top + PANEL_H, 0xF0141C2C);
        gg.fill(left, top, left + PANEL_W, top + 22, 0xFF22324F);
        gg.renderOutline(left, top, PANEL_W, PANEL_H, 0xFF5C8BD6);

        gg.drawCenteredString(this.font, this.title, left + PANEL_W / 2, top + 7, 0xFFFFD66B);

        if (pages.isEmpty()) {
            gg.drawCenteredString(this.font, Component.translatable("screen.ae2lithography.empty"), left + PANEL_W / 2, top + 110, 0xFFAAAAAA);
            return;
        }
        RecipePage p = pages.get(Math.min(page, pages.size() - 1));
        if (p.infoKey() != null) {
            if ("screen.ae2lithography.objective".equals(p.infoKey())) {
                drawObjectiveTree(gg, left, top);
            } else {
                drawInfoPage(gg, left, top, p.infoKey());
            }
            Component pageText = Component.translatable("screen.ae2lithography.page", page + 1, pages.size());
            gg.drawString(this.font, pageText, left + PANEL_W - 12 - this.font.width(pageText), top + 8, 0xFFB8D4F2, false);
            return;
        }
        int x0 = left + 12;
        int contentW = PANEL_W - 24;
        int y = top + 28;

        // Meta line: kind / tier on the left, time + energy on the right
        Component kind = p.chemical() ? Component.translatable("screen.ae2lithography.chemical")
                : Component.translatable("screen.ae2lithography.lithography", p.tier());
        gg.drawString(this.font, kind, x0, y, p.chemical() ? 0xFF7CE8C8 : (p.tier() == 1 ? 0xFF8FD8FF : p.tier() == 2 ? 0xFF9FA8FF : 0xFFE59CFF), false);
        String meta = Component.translatable("screen.ae2lithography.time", p.time()).getString() + "  |  "
                + Component.translatable("screen.ae2lithography.energy", p.energy()).getString();
        gg.drawString(this.font, meta, left + PANEL_W - 12 - this.font.width(meta), y, 0xFFE6D58A, false);
        y += 14;

        // Items
        gg.drawString(this.font, Component.translatable("screen.ae2lithography.items"), x0, y, 0xFF9CC8FF, false);
        y += 11;
        int slotX = x0;
        StringBuilder itemNames = new StringBuilder();
        for (ItemStackSpec spec : p.items()) {
            ItemStack stack = spec.stack();
            gg.renderItem(stack, slotX, y);
            String countText = "x" + spec.count();
            gg.drawString(this.font, countText, slotX + 18, y + 4, 0xFFFFE9A8, true);
            if (itemNames.length() > 0) itemNames.append("、");
            itemNames.append(stack.getHoverName().getString()).append("×").append(spec.count());
            slotX += 54;
        }
        y += 19;
        List<FormattedCharSequence> itemLines = this.font.split(Component.literal(itemNames.toString()), contentW);
        int shown = Math.min(itemLines.size(), 3);
        for (int i = 0; i < shown; i++) {
            gg.drawString(this.font, itemLines.get(i), x0, y, 0xFFDCE6F2, false);
            y += 10;
        }
        if (itemLines.size() > shown) y += 10;
        y += 4;

        // Fluids (2 x 2 grid)
        gg.drawString(this.font, Component.translatable("screen.ae2lithography.fluids"), x0, y, 0xFF9CC8FF, false);
        y += 11;
        for (int i = 0; i < p.fluids().size(); i++) {
            FluidStackSpec spec = p.fluids().get(i);
            int col = i % 2;
            int row = i / 2;
            int fx = x0 + col * 164;
            int fy = y + row * 20;
            gg.fill(fx, fy, fx + 14, fy + 14, 0xFF000000);
            gg.fill(fx + 1, fy + 1, fx + 13, fy + 13, 0xFF000000 | fluidColor(spec.fluid(), spec.stack()));
            gg.renderOutline(fx, fy, 14, 14, 0xFF9FC4F0);
            FluidStack fs = spec.stack();
            String name = this.font.plainSubstrByWidth(fs.getHoverName().getString(), 88);
            gg.drawString(this.font, name, fx + 18, fy + 1, 0xFFE8F4FF, false);
            gg.drawString(this.font, Component.translatable("screen.ae2lithography.amount", spec.amount()), fx + 18, fy + 10, 0xFF9FD8F0, false);
        }
        int fluidRows = Math.max(1, (p.fluids().size() + 1) / 2);
        y += fluidRows * 20 + 2;

        // Result box just above buttons
        int resultY = top + PANEL_H - 56;
        gg.fill(left + 8, resultY, left + PANEL_W - 8, resultY + 24, 0x80213048);
        gg.renderOutline(left + 8, resultY, PANEL_W - 16, 24, 0xFF8A6F3A);
        int rx = left + 14;
        gg.drawString(this.font, "→", rx, resultY + 8, 0xFFFFD66B, false);
        rx += 14;
        if (p.resultItem() != null) {
            ItemStack out = p.resultItem().stack();
            gg.renderItem(out, rx, resultY + 4);
            String text = out.getHoverName().getString() + " " + Component.translatable("screen.ae2lithography.count", p.resultItem().count()).getString();
            gg.drawString(this.font, this.font.plainSubstrByWidth(text, PANEL_W - 78), rx + 20, resultY + 8, 0xFFFFF3C4, false);
        } else if (p.resultFluid() != null) {
            FluidStackSpec rspec = p.resultFluid();
            gg.fill(rx, resultY + 5, rx + 14, resultY + 19, 0xFF000000);
            gg.fill(rx + 1, resultY + 6, rx + 13, resultY + 18, 0xFF000000 | fluidColor(rspec.fluid(), rspec.stack()));
            gg.renderOutline(rx, resultY + 5, 14, 14, 0xFF9FC4F0);
            FluidStack fs = rspec.stack();
            String text = fs.getHoverName().getString() + " " + Component.translatable("screen.ae2lithography.amount", rspec.amount()).getString();
            gg.drawString(this.font, this.font.plainSubstrByWidth(text, PANEL_W - 78), rx + 20, resultY + 8, 0xFFE8FFF4, false);
        }

        Component pageText = Component.translatable("screen.ae2lithography.page", page + 1, pages.size());
        gg.drawString(this.font, pageText, left + PANEL_W - 12 - this.font.width(pageText), top + 8, 0xFFB8D4F2, false);
    }

    private void drawObjectiveTree(GuiGraphics gg, int left, int top) {
        Component title = Component.translatable("screen.ae2lithography.objective.title");
        gg.drawCenteredString(this.font, title, left + PANEL_W / 2, top + 10, 0xFFFFD66B);

        int x0 = left + 12;
        int y = top + 28;
        int lineH = 15;
        for (TreeNode node : OBJECTIVE_TREE) {
            ItemStack stack = stackOf(node.itemId());
            int colX = x0 + node.depth() * 14;
            String branch = node.branch();
            if (!branch.isEmpty()) {
                gg.drawString(this.font, branch, colX, y + 4, 0xFF8FA8C8, false);
            }
            int iconX = colX + this.font.width(branch) + 2;
            Component label = node.labelKey().isEmpty()
                    ? (stack.isEmpty() ? Component.literal("?") : stack.getHoverName())
                    : Component.translatable(node.labelKey());
            int color = node.depth() == 0 ? 0xFFFFD66B : 0xFFDCE6F2;
            if (!stack.isEmpty()) {
                gg.renderItem(stack, iconX, y);
                iconX += 18;
            }
            gg.drawString(this.font, label, iconX, y + 4, color, false);
            y += lineH;
        }
    }

    private ItemStack stackOf(String id) {
        if (id == null) return ItemStack.EMPTY;
        Item item = BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath("ae2lithography", id));
        return item == null ? ItemStack.EMPTY : new ItemStack(item);
    }

    private void drawInfoPage(GuiGraphics gg, int left, int top, String key) {
        gg.drawString(this.font, Component.translatable(key + ".title"), left + 12, top + 30, 0xFFFFD66B, false);
        List<FormattedCharSequence> lines = this.font.split(Component.translatable(key + ".body"), PANEL_W - 24);
        int y = top + 48;
        for (FormattedCharSequence line : lines) {
            if (y > top + PANEL_H - 46) {
                break;
            }
            gg.drawString(this.font, line, left + 12, y, 0xFFDCE6F2, false);
            y += 11;
        }
    }

    private static int fluidColor(net.minecraft.world.level.material.Fluid fluid, FluidStack stack) {
        ResourceLocation key = BuiltInRegistries.FLUID.getKey(fluid);
        if (key.getNamespace().equals("ae2lithography")) {
            ModFluids.Entry entry = ModFluids.byId(key.getPath());
            if (entry != null) return entry.color;
        }
        if (key.getNamespace().equals("minecraft") && key.getPath().equals("water")) return 0x3F76E4;
        return 0x88CCFF;
    }
}
