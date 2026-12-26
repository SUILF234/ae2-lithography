package com.ae2lithography.compat.jei;

import com.ae2lithography.AE2Lithography;
import com.ae2lithography.block.MachineStation;
import com.ae2lithography.recipe.ChemicalSynthesisRecipe;
import com.ae2lithography.recipe.LithographyRecipe;
import com.ae2lithography.registry.ModBlocks;
import com.ae2lithography.registry.ModRecipes;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.constants.VanillaTypes;
import mezz.jei.api.recipe.category.IRecipeCategory;
import mezz.jei.api.registration.IRecipeCatalystRegistration;
import mezz.jei.api.registration.IRecipeCategoryRegistration;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/** JEI integration: one page per process station, plus the chemical synthesizer. */
@JeiPlugin
public class AE2LithographyJeiPlugin implements IModPlugin {
    private static final ResourceLocation UID = ResourceLocation.fromNamespaceAndPath(AE2Lithography.MODID, "jei_plugin");

    private final Map<MachineStation, LithographyRecipeCategory> categories = new EnumMap<>(MachineStation.class);

    @Override
    public ResourceLocation getPluginUid() {
        return UID;
    }

    /** The machines that run a station, in display order. */
    private static List<ItemStack> catalystsFor(MachineStation station) {
        if (station == MachineStation.LITHO) {
            return List.of(
                    new ItemStack(ModBlocks.PHOTOLITHOGRAPHY_MACHINE_ITEM.get()),
                    new ItemStack(ModBlocks.DUV_PHOTOLITHOGRAPHY_MACHINE_ITEM.get()),
                    new ItemStack(ModBlocks.EUV_PHOTOLITHOGRAPHY_MACHINE_ITEM.get()));
        }
        return List.of(new ItemStack(ModBlocks.STATION_ITEMS.get(station).get()));
    }

    @Override
    public void registerCategories(IRecipeCategoryRegistration registration) {
        var guiHelper = registration.getJeiHelpers().getGuiHelper();
        List<IRecipeCategory<?>> all = new ArrayList<>();
        for (MachineStation station : MachineStation.values()) {
            ResourceLocation id = ResourceLocation.fromNamespaceAndPath(AE2Lithography.MODID, "station/" + station.id());
            LithographyRecipeCategory category = new LithographyRecipeCategory(guiHelper, station, id,
                    catalystsFor(station));
            categories.put(station, category);
            all.add(category);
        }
        all.add(new ChemicalSynthesisRecipeCategory(guiHelper));
        registration.addRecipeCategories(all.toArray(new IRecipeCategory<?>[0]));
    }

    @Override
    public void registerRecipes(IRecipeRegistration registration) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft == null || minecraft.level == null) {
            return;
        }
        var manager = minecraft.level.getRecipeManager();
        Map<MachineStation, List<LithographyRecipe>> byStation = new EnumMap<>(MachineStation.class);
        for (MachineStation station : MachineStation.values()) {
            byStation.put(station, new ArrayList<>());
        }
        for (var holder : manager.getAllRecipesFor(ModRecipes.LITHOGRAPHY_TYPE.get())) {
            LithographyRecipe recipe = holder.value();
            byStation.get(MachineStation.byId(recipe.station())).add(recipe);
        }
        categories.forEach((station, category) ->
                registration.addRecipes(category.getRecipeType(), byStation.get(station)));

        List<ChemicalSynthesisRecipe> chemical = manager.getAllRecipesFor(ModRecipes.CHEMICAL_TYPE.get())
                .stream().map(holder -> holder.value()).toList();
        registration.addRecipes(ChemicalSynthesisRecipeCategory.RECIPE_TYPE, chemical);

        // Usage page for the standalone crafting CPU blocks.
        Component cpuInfo = Component.translatable("jei.ae2lithography.cpu.info");
        for (var block : ModBlocks.cpuUnitBlocks()) {
            registration.addIngredientInfo(new ItemStack(block), VanillaTypes.ITEM_STACK, cpuInfo);
        }
        registration.addIngredientInfo(new ItemStack(ModBlocks.CPU_MONITOR.get()), VanillaTypes.ITEM_STACK, cpuInfo);
    }

    @Override
    public void registerRecipeCatalysts(IRecipeCatalystRegistration registration) {
        categories.forEach((station, category) -> registration.addRecipeCatalysts(category.getRecipeType(),
                catalystsFor(station).stream().map(ItemStack::getItem).toArray(Item[]::new)));
        registration.addRecipeCatalysts(ChemicalSynthesisRecipeCategory.RECIPE_TYPE,
                ModBlocks.CHEMICAL_SYNTHESIZER_ITEM.get());
    }
}
