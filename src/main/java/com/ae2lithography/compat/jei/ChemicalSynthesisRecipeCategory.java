package com.ae2lithography.compat.jei;

import com.ae2lithography.AE2Lithography;
import com.ae2lithography.recipe.ChemicalSynthesisRecipe;
import com.ae2lithography.recipe.FluidStackSpec;
import com.ae2lithography.recipe.ItemStackSpec;
import com.ae2lithography.registry.ModBlocks;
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

public class ChemicalSynthesisRecipeCategory implements IRecipeCategory<ChemicalSynthesisRecipe> {
    public static final RecipeType<ChemicalSynthesisRecipe> RECIPE_TYPE = new RecipeType<>(
            ResourceLocation.fromNamespaceAndPath(AE2Lithography.MODID, "chemical_synthesis"), ChemicalSynthesisRecipe.class);

    private final IDrawable icon;

    public ChemicalSynthesisRecipeCategory(IGuiHelper guiHelper) {
        this.icon = guiHelper.createDrawableItemStack(new ItemStack(ModBlocks.CHEMICAL_SYNTHESIZER_ITEM.get()));
    }

    @Override
    public RecipeType<ChemicalSynthesisRecipe> getRecipeType() {
        return RECIPE_TYPE;
    }

    @Override
    public Component getTitle() {
        return Component.translatable("jei.ae2lithography.chemical");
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
    public void setRecipe(IRecipeLayoutBuilder builder, ChemicalSynthesisRecipe recipe, IFocusGroup focuses) {
        builder.addSlot(RecipeIngredientRole.CATALYST, JeiPanels.MACHINE_X, JeiPanels.MACHINE_Y)
                .setStandardSlotBackground().addItemStack(new ItemStack(ModBlocks.CHEMICAL_SYNTHESIZER_ITEM.get()));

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
        FluidStackSpec out = recipe.result();
        builder.addSlot(RecipeIngredientRole.OUTPUT, JeiPanels.OUTPUT_X, JeiPanels.OUTPUT_Y)
                .setOutputSlotBackground()
                .setFluidRenderer(Math.max(1000, out.amount()), false, 16, 16)
                .addFluidStack(out.fluid(), out.amount());
    }

    @Override
    public void createRecipeExtras(mezz.jei.api.gui.widgets.IRecipeExtrasBuilder builder, ChemicalSynthesisRecipe recipe,
                                  mezz.jei.api.gui.ingredient.IRecipeSlotsView recipeSlotsView, IFocusGroup focuses) {
        builder.addDrawable(JeiPanels.chassis(), 0, 0);
        builder.addRecipeArrow(JeiPanels.ARROW_X, JeiPanels.ARROW_Y);
    }

    @Override
    public void draw(ChemicalSynthesisRecipe recipe, IRecipeSlotsView recipeSlotsView, GuiGraphics guiGraphics,
                     double mouseX, double mouseY) {
        JeiPanels.footer(guiGraphics,
                Component.translatable("jei.ae2lithography.chemical.info", recipe.processingTime(), recipe.energy()),
                6, JeiPanels.HEIGHT - 12);
    }
}
