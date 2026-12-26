package com.ae2lithography.compat.jei;

import com.ae2lithography.block.MachineStation;
import com.ae2lithography.recipe.FluidStackSpec;
import com.ae2lithography.recipe.ItemStackSpec;
import com.ae2lithography.recipe.LithographyRecipe;
import mezz.jei.api.gui.builder.IRecipeLayoutBuilder;
import mezz.jei.api.gui.drawable.IDrawable;
import mezz.jei.api.gui.ingredient.IRecipeSlotsView;
import mezz.jei.api.helpers.IGuiHelper;
import mezz.jei.api.recipe.IFocusGroup;
import mezz.jei.api.recipe.RecipeIngredientRole;
import mezz.jei.api.recipe.RecipeType;
import mezz.jei.api.recipe.category.IRecipeCategory;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;

import java.util.List;

/**
 * One JEI page per process station: a bench only lists the recipes it actually
 * runs, so the 100+ process recipes are no longer piled onto a single page.
 */
public class LithographyRecipeCategory implements IRecipeCategory<LithographyRecipe> {
    private final RecipeType<LithographyRecipe> type;
    private final MachineStation station;
    private final IDrawable icon;
    private final Component title;
    private final List<ItemStack> catalysts;

    public LithographyRecipeCategory(IGuiHelper guiHelper, MachineStation station, ResourceLocation id,
                                     List<ItemStack> catalysts) {
        this.station = station;
        this.catalysts = List.copyOf(catalysts);
        this.type = new RecipeType<>(id, LithographyRecipe.class);
        this.icon = guiHelper.createDrawableItemStack(catalysts.get(0));
        this.title = Component.translatable("jei.ae2lithography.station." + station.id());
    }

    public MachineStation station() {
        return station;
    }

    @Override
    public RecipeType<LithographyRecipe> getRecipeType() {
        return type;
    }

    @Override
    public Component getTitle() {
        return title;
    }

    @Override
    public int getWidth() {
        return JeiPanels.WIDTH;
    }

    @Override
    public int getHeight() {
        return JeiPanels.HEIGHT;
    }

    @Override
    public IDrawable getIcon() {
        return icon;
    }

    @Override
    public void setRecipe(IRecipeLayoutBuilder builder, LithographyRecipe recipe, IFocusGroup focuses) {
        builder.addSlot(RecipeIngredientRole.CATALYST, JeiPanels.MACHINE_X, JeiPanels.MACHINE_Y)
                .setStandardSlotBackground().addItemStack(catalysts.get(0));

        List<ItemStackSpec> items = recipe.ingredients();
        for (int i = 0; i < items.size() && i < JeiPanels.ITEM_COLS * JeiPanels.ITEM_ROWS; i++) {
            int col = i % JeiPanels.ITEM_COLS;
            int row = i / JeiPanels.ITEM_COLS;
            builder.addSlot(RecipeIngredientRole.INPUT,
                            JeiPanels.ITEM_X + col * JeiPanels.STEP, JeiPanels.ITEM_Y + row * JeiPanels.STEP)
                    .setStandardSlotBackground().addItemStack(items.get(i).stack());
        }
        List<FluidStackSpec> fluids = recipe.fluids();
        for (int i = 0; i < fluids.size() && i < JeiPanels.FLUID_COLS * JeiPanels.FLUID_ROWS; i++) {
            int col = i % JeiPanels.FLUID_COLS;
            int row = i / JeiPanels.FLUID_COLS;
            builder.addSlot(RecipeIngredientRole.INPUT,
                            JeiPanels.FLUID_X + col * JeiPanels.STEP, JeiPanels.FLUID_Y + row * JeiPanels.STEP)
                    .setStandardSlotBackground().setFluidRenderer(Math.max(1000, fluids.get(i).amount()), false, 16, 16)
                    .addFluidStack(fluids.get(i).fluid(), fluids.get(i).amount());
        }
        builder.addSlot(RecipeIngredientRole.OUTPUT, JeiPanels.OUTPUT_X, JeiPanels.OUTPUT_Y)
                .setOutputSlotBackground()
                .addItemStack(recipe.result().stack());
    }

    @Override
    public void createRecipeExtras(mezz.jei.api.gui.widgets.IRecipeExtrasBuilder builder, LithographyRecipe recipe,
                                   mezz.jei.api.gui.ingredient.IRecipeSlotsView recipeSlotsView, IFocusGroup focuses) {
        builder.addDrawable(JeiPanels.chassis(), 0, 0);
        builder.addRecipeArrow(JeiPanels.ARROW_X, JeiPanels.ARROW_Y);
    }

    @Override
    public void draw(LithographyRecipe recipe, IRecipeSlotsView recipeSlotsView, GuiGraphics guiGraphics,
                     double mouseX, double mouseY) {
        JeiPanels.note(guiGraphics, Component.translatable("jei.ae2lithography.station.tier", recipe.tier()), 4, 6);
        JeiPanels.footer(guiGraphics,
                Component.translatable("jei.ae2lithography.lithography.info", recipe.processingTime(), recipe.energy()),
                6, JeiPanels.HEIGHT - 12);
    }
}
