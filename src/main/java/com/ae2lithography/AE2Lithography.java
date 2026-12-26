package com.ae2lithography;

import com.ae2lithography.capability.SidedHandlers;
import com.ae2lithography.event.StarterGuideEvents;
import com.ae2lithography.event.UpgradeEvents;
import com.ae2lithography.network.MachineSyncPayload;
import com.ae2lithography.network.SideConfigPayload;
import com.ae2lithography.registry.ModMenus;
import com.ae2lithography.upgrade.UpgradeRegistration;
import com.ae2lithography.registry.ModBlocks;
import com.ae2lithography.registry.ModCreativeTabs;
import com.ae2lithography.registry.ModFluids;
import com.ae2lithography.registry.ModItems;
import com.ae2lithography.registry.ModRecipes;
import com.mojang.logging.LogUtils;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import org.slf4j.Logger;

@Mod(AE2Lithography.MODID)
public class AE2Lithography {
    public static final String MODID = "ae2lithography";
    public static final Logger LOGGER = LogUtils.getLogger();

    public AE2Lithography(IEventBus modBus, ModContainer container) {
        ModItems.register(modBus);
        ModBlocks.register(modBus);
        ModFluids.register(modBus);
        ModRecipes.register(modBus);
        ModCreativeTabs.register(modBus);
        ModMenus.register(modBus);
        modBus.addListener(this::registerCapabilities);
        modBus.addListener(this::commonSetup);
        modBus.addListener(this::registerPayloads);
        NeoForge.EVENT_BUS.register(UpgradeEvents.class);
        NeoForge.EVENT_BUS.register(StarterGuideEvents.class);
        LOGGER.info("AE2 Lithography loaded: lithography machines, 30 fluids and 45 AE2 machine boards.");
    }

    private void registerPayloads(RegisterPayloadHandlersEvent event) {
        var registrar = event.registrar("1");
        registrar.playToClient(MachineSyncPayload.TYPE, MachineSyncPayload.STREAM_CODEC, MachineSyncPayload::handle);
        registrar.playToServer(SideConfigPayload.TYPE, SideConfigPayload.STREAM_CODEC, SideConfigPayload::handle);
    }

    /** The standalone crafting CPU blocks share AE2's crafting block entities. */
    private void commonSetup(FMLCommonSetupEvent event) {
        event.enqueueWork(() -> {
            var unitType = ModBlocks.CPU_BE.get();
            for (var block : ModBlocks.cpuUnitBlocks()) {
                block.setBlockEntity(appeng.blockentity.crafting.CraftingBlockEntity.class, unitType, null, null);
            }
            var monitorType = ModBlocks.CPU_MONITOR_BE.get();
            for (var block : ModBlocks.cpuMonitorBlocks()) {
                block.setBlockEntity(appeng.blockentity.crafting.CraftingMonitorBlockEntity.class, monitorType, null, null);
            }
            UpgradeRegistration.registerAll();
        });
    }

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MODID, path);
    }

    private void registerCapabilities(RegisterCapabilitiesEvent event) {

        // The controller exposes no automation surface: every connection goes through
        // the dedicated interface blocks that are part of the multiblock.
        event.registerBlockEntity(Capabilities.ItemHandler.BLOCK, ModBlocks.PORT_BE.get(),
                (be, side) -> be.kind() == com.ae2lithography.block.PortKind.ENERGY_INPUT ? null : be.itemHandler());
        event.registerBlockEntity(Capabilities.FluidHandler.BLOCK, ModBlocks.PORT_BE.get(),
                (be, side) -> be.kind() == com.ae2lithography.block.PortKind.ENERGY_INPUT ? null : be.fluidHandler());
        event.registerBlockEntity(Capabilities.EnergyStorage.BLOCK, ModBlocks.PORT_BE.get(),
                (be, side) -> be.kind() == com.ae2lithography.block.PortKind.ENERGY_INPUT ? be.energyHandler() : null);

        // Process benches are single blocks with no ports, so they expose their own
        // item, fluid and energy surface: hoppers, pipes, Mekanism tanks and cables
        // can plug straight into the front of the machine.
        event.registerBlockEntity(Capabilities.ItemHandler.BLOCK, ModBlocks.MACHINE_BE.get(),
                (be, side) -> be.standalone() ? SidedHandlers.items(be.getItemHandler(), modeOf(be, side)) : null);
        event.registerBlockEntity(Capabilities.FluidHandler.BLOCK, ModBlocks.MACHINE_BE.get(),
                (be, side) -> be.standalone() ? SidedHandlers.fluids(be.getFluidHandler(), modeOf(be, side)) : null);
        // Energy is taken through the multiblock energy port, but also accepted straight on
        // the controller so a cable or cube touching the machine itself still powers it.
        event.registerBlockEntity(Capabilities.EnergyStorage.BLOCK, ModBlocks.MACHINE_BE.get(),
                (be, side) -> SidedHandlers.energy(be.getExternalEnergy(), modeOf(be, side)));
    }

    /** Faces left unset (side == null lookups) behave like the default "both" mode. */
    private static com.ae2lithography.block.MachineSide modeOf(
            com.ae2lithography.blockentity.ProcessMachineBlockEntity be, net.minecraft.core.Direction side) {
        return side == null ? com.ae2lithography.block.MachineSide.BOTH : be.sideMode(side);
    }
}
