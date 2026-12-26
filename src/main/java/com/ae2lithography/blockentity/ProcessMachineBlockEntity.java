package com.ae2lithography.blockentity;

import com.ae2lithography.block.MachineKind;
import com.ae2lithography.blockentity.MachinePortBlockEntity;
import com.ae2lithography.multiblock.MultiblockStructure;
import com.ae2lithography.multiblock.StructurePart;
import com.ae2lithography.block.ProcessMachineBlock;
import com.ae2lithography.recipe.ChemicalSynthesisRecipe;
import com.ae2lithography.recipe.FluidStackSpec;
import com.ae2lithography.recipe.ItemStackSpec;
import com.ae2lithography.recipe.LithographyRecipe;
import com.ae2lithography.registry.ModBlocks;
import com.ae2lithography.registry.ModRecipes;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Containers;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.energy.EnergyStorage;
import net.neoforged.neoforge.energy.IEnergyStorage;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.fluids.capability.templates.FluidTank;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.ItemStackHandler;
import java.util.Map;
import org.jetbrains.annotations.Nullable;

import java.util.EnumMap;
import java.util.List;

import appeng.api.upgrades.IUpgradeInventory;
import appeng.api.upgrades.IUpgradeableObject;
import appeng.api.upgrades.UpgradeInventories;
import com.ae2lithography.block.MachineSide;
import com.ae2lithography.menu.ProcessMachineMenu;
import com.ae2lithography.upgrade.MachineUpgrades;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;

public class ProcessMachineBlockEntity extends BlockEntity implements IUpgradeableObject, MenuProvider {
    public static final int INPUT_SLOTS = 36;
    public static final int OUTPUT_SLOT = INPUT_SLOTS;
    public static final int TANK_CAPACITY = 16000;
    public static final int TANK_COUNT = 6;
    public static final int ENERGY_CAPACITY = 100000;
    public static final int UPGRADE_SLOTS = 8;

    private final MachineKind kind;
    private final int tier;
    @Nullable
    private final com.ae2lithography.block.MachineStation station;
    private final boolean standalone;

    private final MachineItemHandler items = new MachineItemHandler(INPUT_SLOTS + 1);
    private final FluidTank[] inputTanks = new FluidTank[TANK_COUNT];
    private final FluidTank outputTank;
    private final MachineEnergyStorage energy = new MachineEnergyStorage(ENERGY_CAPACITY, 2000, 2000, 0);
    /** Per-machine switch for the auto export upgrade, toggled from the configuration page. */
    private boolean autoEjectEnabled = false;

    private int progress;
    private boolean formed;
    private int structureCooldown;
    private String activeRecipeId = "";
    @Nullable
    private Object activeRecipe;
    private boolean activeResolved;

    private final IUpgradeInventory upgrades;
    private final EnumMap<Direction, MachineSide> sideModes = new EnumMap<>(Direction.class);
    private int activeSets = 1;
    private int exportCooldown;

    private final IItemHandler automationItems = new IItemHandler() {
        @Override public int getSlots() { return INPUT_SLOTS + 1; }
        @Override public ItemStack getStackInSlot(int slot) { return items.getStackInSlot(slot); }
        @Override public ItemStack insertItem(int slot, ItemStack stack, boolean simulate) {
            if (slot < 0 || slot >= INPUT_SLOTS) return stack;
            return items.insertItem(slot, stack, simulate);
        }
        @Override public ItemStack extractItem(int slot, int amount, boolean simulate) {
            if (slot != OUTPUT_SLOT) return ItemStack.EMPTY;
            return items.internalExtract(slot, amount, simulate);
        }
        @Override public int getSlotLimit(int slot) { return 64; }
        @Override public boolean isItemValid(int slot, ItemStack stack) { return slot >= 0 && slot < INPUT_SLOTS && items.isItemValid(slot, stack); }
    };

    private final IFluidHandler automationFluids = new IFluidHandler() {
        @Override public int getTanks() { return TANK_COUNT + 1; }
        @Override public FluidStack getFluidInTank(int tank) {
            return tank == TANK_COUNT ? outputTank.getFluid() : inputTanks[tank].getFluid();
        }
        @Override public int getTankCapacity(int tank) {
            // live capacities: capacity upgrades double the tanks, a static value here would
            // make buckets and pipes stop at the un-upgraded size
            if (tank == TANK_COUNT) {
                return outputTank.getCapacity();
            }
            return tank >= 0 && tank < TANK_COUNT ? inputTanks[tank].getCapacity() : TANK_CAPACITY;
        }
        @Override public boolean isFluidValid(int tank, FluidStack stack) { return tank >= 0 && tank < TANK_COUNT; }
        @Override public int fill(FluidStack resource, FluidAction action) {
            if (resource.isEmpty()) return 0;
            FluidStack remaining = resource.copy();
            int total = 0;
            for (int i = 0; i < TANK_COUNT && !remaining.isEmpty(); i++) {
                int filled = inputTanks[i].fill(remaining, action);
                if (filled > 0) {
                    total += filled;
                    remaining.shrink(filled);
                }
            }
            return total;
        }
        @Override public FluidStack drain(FluidStack resource, FluidAction action) {
            return outputTank.drain(resource, action);
        }
        @Override public FluidStack drain(int maxDrain, FluidAction action) {
            return outputTank.drain(maxDrain, action);
        }
    };

    private final IEnergyStorage automationEnergy = new IEnergyStorage() {
        @Override public int receiveEnergy(int maxReceive, boolean simulate) { return energy.receiveEnergy(maxReceive, simulate); }
        @Override public int extractEnergy(int maxExtract, boolean simulate) { return 0; }
        @Override public int getEnergyStored() { return energy.getEnergyStored(); }
        @Override public int getMaxEnergyStored() { return energy.getMaxEnergyStored(); }
        @Override public boolean canExtract() { return false; }
        @Override public boolean canReceive() { return true; }
    };

    public ProcessMachineBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlocks.MACHINE_BE.get(), pos, state);
        if (state.getBlock() instanceof ProcessMachineBlock machine) {
            this.kind = machine.kind();
            this.tier = machine.tier();
            // the big lithography controllers are the machines that own the "litho" recipes
            this.station = machine.station() == null && machine.kind() == MachineKind.LITHOGRAPHY
                    ? com.ae2lithography.block.MachineStation.LITHO : machine.station();
            this.standalone = machine.standalone();
        } else {
            this.kind = MachineKind.LITHOGRAPHY;
            this.tier = 1;
            this.station = com.ae2lithography.block.MachineStation.LITHO;
            this.standalone = false;
        }
        if (this.standalone) {
            // a bench is its own machine: nothing to assemble, always ready
            this.formed = true;
        }
        for (int i = 0; i < TANK_COUNT; i++) {
            inputTanks[i] = new ChangeListeningTank();
        }
        outputTank = new ChangeListeningTank();
        for (Direction dir : Direction.values()) {
            sideModes.put(dir, MachineSide.BOTH);
        }
        this.upgrades = UpgradeInventories.forMachine(state.getBlock().asItem(), UPGRADE_SLOTS, this::onUpgradesChanged);
    }

    public MachineKind kind() { return kind; }
    public int tier() { return tier; }
    public @Nullable com.ae2lithography.block.MachineStation station() { return station; }
    public boolean standalone() { return standalone; }
    public String stationId() { return station == null ? "" : station.id(); }
    public boolean autoEjectEnabled() { return autoEjectEnabled; }
    public void setAutoEjectEnabled(boolean value) {
        if (autoEjectEnabled != value) {
            autoEjectEnabled = value;
            setChanged();
        }
    }
    public MachineItemHandler items() { return items; }
    public FluidTank inputTank(int i) { return inputTanks[i]; }
    public FluidTank outputTank() { return outputTank; }
    public MachineEnergyStorage energy() { return energy; }
    public IItemHandler getItemHandler() { return automationItems; }
    public IFluidHandler getFluidHandler() { return automationFluids; }
    public IEnergyStorage getExternalEnergy() { return automationEnergy; }
    public int progress() { return progress; }
    public String activeRecipeId() { return activeRecipeId; }
    @Override
    public IUpgradeInventory getUpgrades() { return upgrades; }

    public IUpgradeInventory upgrades() { return upgrades; }
    public MachineSide sideMode(Direction side) { return sideModes.getOrDefault(side, MachineSide.BOTH); }
    public void setSideMode(Direction side, MachineSide mode) { sideModes.put(side, mode); setChanged(); }
    public int progressTicks() { return progress; }
    public int progressTotal() { return activeRecipe == null ? 0 : activeTime(); }
    public int outputSets() { return activeSets; }
    public int energyStored() { return energy.getEnergyStored(); }
    public int energyCapacity() { return energy.getMaxEnergyStored(); }

    private class ChangeListeningTank extends FluidTank {
        ChangeListeningTank() {
            super(TANK_CAPACITY);
        }

        @Override
        protected void onContentsChanged() {
            setChanged();
        }
    }

    public static class MachineItemHandler extends ItemStackHandler {
        public MachineItemHandler(int size) {
            super(size);
        }

        @Override
        public boolean isItemValid(int slot, ItemStack stack) {
            // The output slot must accept finished products; automation is restricted separately
            // by automationItems.insertItem, which only exposes slots 0..INPUT_SLOTS-1.
            return slot >= 0 && slot <= OUTPUT_SLOT;
        }

        public ItemStack internalExtract(int slot, int amount, boolean simulate) {
            return super.extractItem(slot, amount, simulate);
        }

        public void internalSet(int slot, ItemStack stack) {
            super.setStackInSlot(slot, stack);
        }
    }

    public static class MachineEnergyStorage extends EnergyStorage {
        public MachineEnergyStorage(int capacity, int maxReceive, int maxExtract, int energy) {
            super(capacity, maxReceive, maxExtract, energy);
        }

        public void setEnergy(int value) {
            this.energy = Math.max(0, Math.min(value, this.capacity));
        }

        public void setCapacity(int value) {
            this.capacity = Math.max(1000, value);
            if (this.energy > this.capacity) {
                this.energy = this.capacity;
            }
        }
    }

    // ------------------------------------------------------------------ ticking

    public static void serverTick(ServerLevel level, BlockPos pos, BlockState state, ProcessMachineBlockEntity be) {
        be.tickStructure(level);
        if (!be.formed) {
            return;
        }
        be.tickAutoExport(level);
        if (be.redstoneHold(level)) {
            return;
        }
        if (be.activeRecipe == null && !be.activeRecipeId.isEmpty() && !be.activeResolved) {
            be.resolveActive(level);
        }
        if (be.activeRecipe != null) {
            be.tickActive(level);
        } else {
            be.tryStart(level);
        }
    }

    public boolean formed() {
        return formed;
    }

    /** Forces a structure re-check on the next tick (called on neighbour changes). */
    public void markStructureDirty() {
        structureCooldown = 0;
    }

    /** True when this controller currently has a linked, formed shell. */
    public boolean canWork() {
        return formed;
    }

    /** Re-validates the multiblock every second and keeps the ports wired up. */
    private void tickStructure(ServerLevel level) {
        if (standalone) {
            if (!formed) {
                formed = true;
                setChanged();
            }
            return;
        }
        if (--structureCooldown > 0) {
            return;
        }
        structureCooldown = 20;
        MultiblockStructure structure = MultiblockStructure.forBlock(getBlockState().getBlock());
        if (structure == null) {
            return;
        }
        Direction facing = getBlockState().hasProperty(ProcessMachineBlock.FACING)
                ? getBlockState().getValue(ProcessMachineBlock.FACING) : Direction.NORTH;
        boolean valid = structure.validate(level, worldPosition, facing).valid();
        if (valid != formed) {
            formed = valid;
            BlockState state = getBlockState();
            if (state.hasProperty(ProcessMachineBlock.FORMED) && state.getValue(ProcessMachineBlock.FORMED) != valid) {
                level.setBlock(worldPosition, state.setValue(ProcessMachineBlock.FORMED, valid), Block.UPDATE_CLIENTS);
            }
            setChanged();
            if (!valid) {
                activeRecipe = null;
                activeRecipeId = "";
                activeResolved = true;
                progress = 0;
                updateLit(level, false);
            }
        }
        if (valid) {
            alignShell(level, structure, facing);
            bindPorts(level, structure, facing);
        }
    }

    /**
     * Turns every structural block to match the controller: casings and optics follow the
     * controller facing, interface blocks face away from the machine body.
     */
    private void alignShell(ServerLevel level, MultiblockStructure structure, Direction facing) {
        for (Map.Entry<BlockPos, StructurePart> entry : structure.parts().entrySet()) {
            StructurePart part = entry.getValue();
            if (part == null) {
                continue;
            }
            BlockPos pos = worldPosition.offset(MultiblockStructure.rotate(entry.getKey(), facing));
            BlockState state = level.getBlockState(pos);
            if (!state.hasProperty(BlockStateProperties.HORIZONTAL_FACING)) {
                continue;
            }
            Direction wanted = part.isPort()
                    ? MultiblockStructure.rotate(structure.outward(entry.getKey()), facing)
                    : facing;
            if (state.getValue(BlockStateProperties.HORIZONTAL_FACING) != wanted) {
                level.setBlock(pos, state.setValue(BlockStateProperties.HORIZONTAL_FACING, wanted),
                        Block.UPDATE_CLIENTS);
            }
        }
    }

    private void bindPorts(ServerLevel level, MultiblockStructure structure, Direction facing) {
        for (BlockPos portPos : structure.portPositions(worldPosition, facing)) {
            if (level.getBlockEntity(portPos) instanceof MachinePortBlockEntity port) {
                port.setMaster(worldPosition);
            }
        }
    }

    /** Detaches every port of this structure (called when the controller is removed). */
    public void clearPorts(ServerLevel level) {
        MultiblockStructure structure = MultiblockStructure.forBlock(getBlockState().getBlock());
        if (structure == null) {
            return;
        }
        Direction facing = getBlockState().hasProperty(ProcessMachineBlock.FACING)
                ? getBlockState().getValue(ProcessMachineBlock.FACING) : Direction.NORTH;
        for (BlockPos portPos : structure.portPositions(worldPosition, facing)) {
            if (level.getBlockEntity(portPos) instanceof MachinePortBlockEntity port) {
                port.setMaster(null);
            }
        }
    }

    /** Prints the missing structure blocks, capped so the chat stays readable. */
    public void sendStructureHint(Player player) {
        if (standalone) {
            player.sendSystemMessage(Component.translatable("message.ae2lithography.bench.ready")
                    .withStyle(ChatFormatting.GRAY));
            return;
        }
        MultiblockStructure structure = MultiblockStructure.forBlock(getBlockState().getBlock());
        if (structure == null || !(level instanceof ServerLevel server)) {
            return;
        }
        Direction facing = getBlockState().hasProperty(ProcessMachineBlock.FACING)
                ? getBlockState().getValue(ProcessMachineBlock.FACING) : Direction.NORTH;
        MultiblockStructure.Validation result = structure.validate(server, worldPosition, facing);
        player.sendSystemMessage(Component.translatable("message.ae2lithography.structure.incomplete",
                structure.size(), result.missing().size()).withStyle(ChatFormatting.GOLD));
        int shown = 0;
        for (MultiblockStructure.Missing missing : result.missing()) {
            if (shown++ >= 6) {
                player.sendSystemMessage(Component.translatable("message.ae2lithography.structure.more")
                        .withStyle(ChatFormatting.GRAY));
                break;
            }
            player.sendSystemMessage(missing.describe().withStyle(ChatFormatting.GRAY));
        }
        player.sendSystemMessage(Component.translatable("message.ae2lithography.structure.help")
                .withStyle(ChatFormatting.DARK_GRAY));
    }

    private void resolveActive(ServerLevel level) {
        activeResolved = true;
        ResourceLocation id = ResourceLocation.tryParse(activeRecipeId);
        if (id == null) {
            clearActive();
            return;
        }
        RecipeHolder<?> holder = level.getRecipeManager().byKey(id).orElse(null);
        if (holder == null) {
            clearActive();
            return;
        }
        if (kind == MachineKind.LITHOGRAPHY && holder.value() instanceof LithographyRecipe lr
                && lr.tier() <= tier && runs(lr)) {
            activeRecipe = lr;
        } else if (kind == MachineKind.CHEMICAL && holder.value() instanceof ChemicalSynthesisRecipe cr && cr.tier() <= tier) {
            activeRecipe = cr;
        } else {
            clearActive();
        }
    }

    /** True when at least one input slot or input tank holds something. */
    private boolean hasAnyInput() {
        for (int i = 0; i < INPUT_SLOTS; i++) {
            if (!items.getStackInSlot(i).isEmpty()) {
                return true;
            }
        }
        for (FluidTank tank : inputTanks) {
            if (!tank.getFluid().isEmpty()) {
                return true;
            }
        }
        return false;
    }

    /** True when this machine is the bench that owns the recipe's station. */
    private boolean runs(LithographyRecipe recipe) {
        return stationId().equals(recipe.station());
    }

    private int baseTime() {
        if (activeRecipe instanceof LithographyRecipe lr) return lr.processingTime();
        if (activeRecipe instanceof ChemicalSynthesisRecipe cr) return cr.processingTime();
        return 0;
    }

    private int baseEnergyPerTick() {
        if (activeRecipe instanceof LithographyRecipe lr) return lr.energyPerTick();
        if (activeRecipe instanceof ChemicalSynthesisRecipe cr) return cr.energyPerTick();
        return 1;
    }

    private int activeTime() {
        int base = baseTime();
        if (base <= 0) return 0;
        if (creative()) return 1;
        return Math.max(1, (int) Math.round(base * timeMultiplier()));
    }

    private int activeEnergyPerTick() {
        int base = baseEnergyPerTick();
        if (creative()) return 0;
        return Math.max(0, (int) Math.round(base * energyMultiplier()));
    }

    private void tickActive(ServerLevel level) {
        int perTick = activeEnergyPerTick();
        if (perTick > 0 && energy.getEnergyStored() < perTick) {
            updateLit(level, false);
            return;
        }
        if (perTick > 0) {
            energy.extractEnergy(perTick, false);
        }
        progress++;
        updateLit(level, true);
        // guard against a zero-length recipe: it would otherwise restart every single tick
        if (progress >= Math.max(1, activeTime())) {
            finishActive(level);
            progress = 0;
            clearActive();
            updateLit(level, false);
            setChanged();
            tryStart(level);
        }
    }

    private void updateLit(ServerLevel level, boolean lit) {
        BlockState state = getBlockState();
        if (state.hasProperty(ProcessMachineBlock.LIT) && state.getValue(ProcessMachineBlock.LIT) != lit) {
            level.setBlock(getBlockPos(), state.setValue(ProcessMachineBlock.LIT, lit), 3);
        }
    }

    private void finishActive(ServerLevel level) {
        if (activeRecipe instanceof LithographyRecipe lr) {
            ItemStack outStack = lr.result().stack();
            int total = outStack.getCount() * activeSets;
            for (int i = 0; i < fortuneModules(); i++) {
                if (level.random.nextFloat() < 0.25F) {
                    total += outStack.getCount();
                }
            }
            ItemStack produced = outStack.copyWithCount(total);
            ItemStack remainder = items.insertItem(OUTPUT_SLOT, produced, false);
            if (!remainder.isEmpty()) {
                Containers.dropItemStack(level, getBlockPos().getX() + 0.5, getBlockPos().getY() + 1.0, getBlockPos().getZ() + 0.5, remainder);
            }
        } else if (activeRecipe instanceof ChemicalSynthesisRecipe cr) {
            FluidStack out = cr.result().stack();
            int amount = out.getAmount() * activeSets;
            for (int i = 0; i < fortuneModules(); i++) {
                if (level.random.nextFloat() < 0.25F) {
                    amount += out.getAmount();
                }
            }
            // Never fill more than the tank can hold: the second fill used to be a silent no-op
            // that destroyed the overflow produced by yield modules.
            FluidStack current = outputTank.getFluid();
            int room = current.isEmpty() || current.getFluid() == out.getFluid()
                    ? outputTank.getCapacity() - current.getAmount() : 0;
            int accepted = Math.min(amount, room);
            if (accepted > 0) {
                outputTank.fill(new FluidStack(out.getFluid(), accepted), IFluidHandler.FluidAction.EXECUTE);
            }
        }
    }

    private void clearActive() {
        activeRecipe = null;
        activeRecipeId = "";
        activeResolved = true;
        activeSets = 1;
        updateBlockLitClientless();
    }

    private void updateBlockLitClientless() {
        if (level instanceof ServerLevel sl) {
            BlockState state = getBlockState();
            if (state.hasProperty(ProcessMachineBlock.LIT) && state.getValue(ProcessMachineBlock.LIT)) {
                sl.setBlock(getBlockPos(), state.setValue(ProcessMachineBlock.LIT, false), 3);
            }
        }
    }

    private void tryStart(ServerLevel level) {
        // Idle machines are the common case: without this check every empty machine rescanned
        // the whole recipe list every tick, which is what made big machine halls stutter.
        if (!hasAnyInput()) {
            return;
        }
        if (kind == MachineKind.LITHOGRAPHY) {
            List<RecipeHolder<LithographyRecipe>> holders = level.getRecipeManager().getAllRecipesFor(ModRecipes.LITHOGRAPHY_TYPE.get());
            LithographyRecipe bestRecipe = null;
            String bestId = "";
            int bestSets = 0;
            int bestScore = Integer.MIN_VALUE;
            for (RecipeHolder<LithographyRecipe> holder : holders) {
                LithographyRecipe recipe = holder.value();
                if (recipe.tier() > tier) continue;
                if (!runs(recipe)) continue;
                if (!matches(recipe.ingredients(), recipe.fluids())) continue;
                int sets = maxSets(recipe.ingredients(), recipe.fluids(), recipe.result().stack());
                if (sets <= 0) continue;
                if (!canFitLithoResult(recipe, sets)) continue;
                int score = specificity(recipe.ingredients(), recipe.fluids());
                String id = holder.id().toString();
                // the most specific recipe wins, ties broken by id, so a machine can never
                // quietly fall back to some other recipe that happens to be satisfied too
                if (score > bestScore || (score == bestScore && id.compareTo(bestId) < 0)) {
                    bestScore = score;
                    bestRecipe = recipe;
                    bestId = id;
                    bestSets = sets;
                }
            }
            if (bestRecipe != null) {
                consume(bestRecipe.ingredients(), bestRecipe.fluids(), bestSets);
                activeSets = bestSets;
                activeRecipe = bestRecipe;
                activeRecipeId = bestId;
                activeResolved = true;
                progress = 0;
                setChanged();
            }
        } else {
            List<RecipeHolder<ChemicalSynthesisRecipe>> holders = level.getRecipeManager().getAllRecipesFor(ModRecipes.CHEMICAL_TYPE.get());
            ChemicalSynthesisRecipe bestRecipe = null;
            String bestId = "";
            int bestSets = 0;
            int bestScore = Integer.MIN_VALUE;
            for (RecipeHolder<ChemicalSynthesisRecipe> holder : holders) {
                ChemicalSynthesisRecipe recipe = holder.value();
                if (recipe.tier() > tier) continue;
                if (!matches(recipe.ingredients(), recipe.fluids())) continue;
                int sets = maxSets(recipe.ingredients(), recipe.fluids(), ItemStack.EMPTY);
                if (sets <= 0) continue;
                // trim the batch to what the output tank can hold instead of dropping the recipe
                sets = clampToTank(recipe, sets);
                if (sets <= 0) continue;
                int score = specificity(recipe.ingredients(), recipe.fluids());
                String id = holder.id().toString();
                // same rule as the lithography benches: the most specific recipe wins, ties by id,
                // so a reactor can never quietly run a simpler recipe that also happens to match
                if (score > bestScore || (score == bestScore && id.compareTo(bestId) < 0)) {
                    bestScore = score;
                    bestRecipe = recipe;
                    bestId = id;
                    bestSets = sets;
                }
            }
            if (bestRecipe != null) {
                consume(bestRecipe.ingredients(), bestRecipe.fluids(), bestSets);
                activeSets = bestSets;
                activeRecipe = bestRecipe;
                activeRecipeId = bestId;
                activeResolved = true;
                progress = 0;
                setChanged();
            }
        }
    }

    private boolean matches(List<ItemStackSpec> ingredients, List<FluidStackSpec> fluids) {
        for (ItemStackSpec spec : ingredients) {
            int have = 0;
            for (int i = 0; i < INPUT_SLOTS; i++) {
                ItemStack stack = items.getStackInSlot(i);
                if (!stack.isEmpty() && stack.is(spec.item())) {
                    have += stack.getCount();
                }
            }
            if (have < spec.count()) return false;
        }
        for (FluidStackSpec spec : fluids) {
            int have = 0;
            for (FluidTank tank : inputTanks) {
                FluidStack fluid = tank.getFluid();
                if (!fluid.isEmpty() && fluid.getFluid() == spec.fluid()) {
                    have += fluid.getAmount();
                }
            }
            if (have < spec.amount()) return false;
        }
        return true;
    }

    /** Richer ingredient lists win: a recipe that needs more can never be shadowed by a simpler one. */
    private static int specificity(List<ItemStackSpec> ingredients, List<FluidStackSpec> fluids) {
        int score = ingredients.size() * 32 + fluids.size() * 16;
        for (ItemStackSpec spec : ingredients) {
            score += spec.count();
        }
        for (FluidStackSpec spec : fluids) {
            score += spec.amount() / 100;
        }
        return score;
    }

    private boolean canFitLithoResult(LithographyRecipe recipe, int sets) {
        ItemStack out = recipe.result().stack();
        ItemStack current = items.getStackInSlot(OUTPUT_SLOT);
        int incoming = out.getCount() * sets;
        if (current.isEmpty()) {
            return incoming <= Math.min(out.getMaxStackSize(), items.getSlotLimit(OUTPUT_SLOT));
        }
        if (!ItemStack.isSameItemSameComponents(current, out)) return false;
        return current.getCount() + incoming <= Math.min(out.getMaxStackSize(), items.getSlotLimit(OUTPUT_SLOT));
    }

    private boolean canFitChemicalResult(ChemicalSynthesisRecipe recipe, int sets) {
        FluidStack out = recipe.result().stack();
        FluidStack current = outputTank.getFluid();
        int incoming = out.getAmount() * sets;
        if (current.isEmpty()) return incoming <= outputTank.getCapacity();
        if (current.getFluid() != out.getFluid()) return false;
        return current.getAmount() + incoming <= outputTank.getCapacity();
    }

    /** Largest batch of this chemical recipe the output tank can currently accept. */
    private int clampToTank(ChemicalSynthesisRecipe recipe, int sets) {
        FluidStack out = recipe.result().stack();
        int per = out.getAmount();
        if (per <= 0) {
            return sets;
        }
        FluidStack current = outputTank.getFluid();
        int room;
        if (current.isEmpty()) {
            room = outputTank.getCapacity();
        } else if (current.getFluid() == out.getFluid()) {
            room = outputTank.getCapacity() - current.getAmount();
        } else {
            return 0;
        }
        return Math.min(sets, room / per);
    }

    /** How many parallel copies of this recipe can be started right now. */
    private int maxSets(List<ItemStackSpec> ingredients, List<FluidStackSpec> fluids, ItemStack result) {
        int parallel = parallelFactor();
        if (parallel <= 1) {
            return 1;
        }
        int limit = parallel;
        for (ItemStackSpec spec : ingredients) {
            int have = 0;
            for (int i = 0; i < INPUT_SLOTS; i++) {
                ItemStack stack = items.getStackInSlot(i);
                if (!stack.isEmpty() && stack.is(spec.item())) {
                    have += stack.getCount();
                }
            }
            limit = Math.min(limit, have / Math.max(1, spec.count()));
        }
        for (FluidStackSpec spec : fluids) {
            int have = 0;
            for (FluidTank tank : inputTanks) {
                FluidStack fluid = tank.getFluid();
                if (!fluid.isEmpty() && fluid.getFluid() == spec.fluid()) {
                    have += fluid.getAmount();
                }
            }
            int perSet = fluidPerSet(spec.amount());
            limit = Math.min(limit, have / Math.max(1, perSet));
        }
        if (!result.isEmpty()) {
            ItemStack current = items.getStackInSlot(OUTPUT_SLOT);
            int room = Math.min(result.getMaxStackSize(), items.getSlotLimit(OUTPUT_SLOT))
                    - (current.isEmpty() ? 0 : current.getCount());
            limit = Math.min(limit, room / Math.max(1, result.getCount()));
        }
        return Math.max(0, Math.min(limit, parallel));
    }

    private int fluidPerSet(int baseAmount) {
        return Math.max(1, (int) Math.round(baseAmount * fluidMultiplier()));
    }

    private void consume(List<ItemStackSpec> ingredients, List<FluidStackSpec> fluids, int sets) {
        for (ItemStackSpec spec : ingredients) {
            int remaining = spec.count() * sets;
            for (int i = 0; i < INPUT_SLOTS && remaining > 0; i++) {
                ItemStack stack = items.getStackInSlot(i);
                if (!stack.isEmpty() && stack.is(spec.item())) {
                    int take = Math.min(remaining, stack.getCount());
                    items.internalExtract(i, take, false);
                    remaining -= take;
                }
            }
        }
        for (FluidStackSpec spec : fluids) {
            int remaining = fluidPerSet(spec.amount()) * sets;
            for (FluidTank tank : inputTanks) {
                if (remaining <= 0) break;
                FluidStack fluid = tank.getFluid();
                if (!fluid.isEmpty() && fluid.getFluid() == spec.fluid()) {
                    int take = Math.min(remaining, fluid.getAmount());
                    FluidStack drained = tank.drain(take, IFluidHandler.FluidAction.EXECUTE);
                    remaining -= drained.getAmount();
                }
            }
        }
        setChanged();
    }

    // ------------------------------------------------------------------ upgrades

    public int countUpgrade(String id) {
        Item item = MachineUpgrades.get(id);
        if (item == null || item == net.minecraft.world.item.Items.AIR) {
            return 0;
        }
        return upgrades.getInstalledUpgrades(item);
    }

    public boolean creative() {
        return countUpgrade(MachineUpgrades.CREATIVE) > 0;
    }

    private int speedCards() {
        return countUpgrade(MachineUpgrades.AE2_SPEED);
    }

    private int energyCards() {
        return countUpgrade(MachineUpgrades.AE2_ENERGY);
    }

    /** AE2 speed cards stack with the overclock module; the creative upgrade is instant. */
    public double timeMultiplier() {
        double[] speed = { 1.0, 0.6, 0.45, 0.34, 0.25 };
        double factor = speed[Math.min(4, speedCards())];
        factor *= Math.pow(0.5, countUpgrade(MachineUpgrades.OVERCLOCK));
        return factor;
    }

    public double energyMultiplier() {
        double[] energySteps = { 1.0, 0.9, 0.8, 0.7, 0.6 };
        double factor = energySteps[Math.min(4, energyCards())];
        factor *= Math.pow(0.6, countUpgrade(MachineUpgrades.EFFICIENCY));
        factor *= Math.pow(2.0, countUpgrade(MachineUpgrades.OVERCLOCK));
        return factor;
    }

    public double fluidMultiplier() {
        return Math.pow(0.75, countUpgrade(MachineUpgrades.FLUID_SAVER));
    }

    public int parallelFactor() {
        return 1 + countUpgrade(MachineUpgrades.PARALLEL) + (creative() ? 3 : 0);
    }

    private int fortuneModules() {
        return countUpgrade(MachineUpgrades.FORTUNE);
    }

    private int capacityModules() {
        return countUpgrade(MachineUpgrades.CAPACITY) + countUpgrade(MachineUpgrades.AE2_CAPACITY);
    }

    private void onUpgradesChanged() {
        refreshCapacity();
        setChanged();
    }

    /** Capacity modules double the tanks and the internal energy buffer. */
    private void refreshCapacity() {
        double factor = Math.pow(2.0, capacityModules());
        int tankSize = (int) Math.min(Integer.MAX_VALUE, Math.round(TANK_CAPACITY * factor));
        for (FluidTank tank : inputTanks) {
            tank.setCapacity(tankSize);
            if (tank.getFluidAmount() > tankSize) {
                tank.drain(tank.getFluidAmount() - tankSize, IFluidHandler.FluidAction.EXECUTE);
            }
        }
        outputTank.setCapacity(tankSize);
        if (outputTank.getFluidAmount() > tankSize) {
            outputTank.drain(outputTank.getFluidAmount() - tankSize, IFluidHandler.FluidAction.EXECUTE);
        }
        energy.setCapacity((int) Math.min(Integer.MAX_VALUE, Math.round(ENERGY_CAPACITY * factor)));
    }

    /** Auto export module pushes finished products into the neighbouring blocks. */
    private void tickAutoExport(ServerLevel level) {
        // every machine can eject its products on its own, the switch lives on the config page
        if (!autoEjectEnabled) {
            return;
        }
        if (--exportCooldown > 0) {
            return;
        }
        exportCooldown = 20;
        ItemStack out = items.getStackInSlot(OUTPUT_SLOT);
        if (!out.isEmpty()) {
            ItemStack remaining = out.copy();
            for (Direction dir : Direction.values()) {
                // a face switched to input or off must not receive the products
                if (!sideMode(dir).allowsExtract()) {
                    continue;
                }
                var handler = level.getCapability(net.neoforged.neoforge.capabilities.Capabilities.ItemHandler.BLOCK,
                        worldPosition.relative(dir), dir.getOpposite());
                if (handler == null) {
                    continue;
                }
                for (int i = 0; i < handler.getSlots() && !remaining.isEmpty(); i++) {
                    remaining = handler.insertItem(i, remaining, false);
                }
                if (remaining.isEmpty()) {
                    break;
                }
            }
            if (remaining.getCount() != out.getCount()) {
                items.internalSet(OUTPUT_SLOT, remaining);
                setChanged();
            }
        }
        FluidStack fluid = outputTank.getFluid();
        if (!fluid.isEmpty()) {
            FluidStack remaining = fluid.copy();
            for (Direction dir : Direction.values()) {
                if (!sideMode(dir).allowsExtract()) {
                    continue;
                }
                var handler = level.getCapability(net.neoforged.neoforge.capabilities.Capabilities.FluidHandler.BLOCK,
                        worldPosition.relative(dir), dir.getOpposite());
                if (handler == null) {
                    continue;
                }
                int filled = handler.fill(remaining, IFluidHandler.FluidAction.EXECUTE);
                remaining.shrink(filled);
                if (remaining.isEmpty()) {
                    break;
                }
            }
            int sent = fluid.getAmount() - remaining.getAmount();
            if (sent > 0) {
                outputTank.drain(sent, IFluidHandler.FluidAction.EXECUTE);
                setChanged();
            }
        }
    }

    /** AE2 redstone card: the machine holds while no redstone signal reaches it. */
    private boolean redstoneHold(ServerLevel level) {
        return countUpgrade(MachineUpgrades.AE2_REDSTONE) > 0 && !level.hasNeighborSignal(worldPosition);
    }

    // ------------------------------------------------------------------ menu

    @Override
    public Component getDisplayName() {
        return getBlockState().getBlock().getName();
    }

    @Override
    public AbstractContainerMenu createMenu(int containerId, Inventory playerInventory, Player player) {
        return new ProcessMachineMenu(containerId, playerInventory, this);
    }

    // ------------------------------------------------------------------ player interaction helpers

    public int insertInput(ItemStack stack) {
        return insertInput(stack, false);
    }

    public int insertInput(ItemStack stack, boolean simulate) {
        if (stack.isEmpty()) return 0;
        int before = stack.getCount();
        ItemStack remaining = stack.copy();
        for (int i = 0; i < INPUT_SLOTS && !remaining.isEmpty(); i++) {
            remaining = items.insertItem(i, remaining, simulate);
        }
        int inserted = before - remaining.getCount();
        if (!simulate && inserted > 0) setChanged();
        return inserted;
    }

    /** Bench feedback when the inserted item is not part of any of its recipes. */
    public void sendNoRecipeHint(Player player) {
        player.sendSystemMessage(Component.translatable("message.ae2lithography.no_recipe")
                .withStyle(ChatFormatting.GRAY));
    }

    public void sendInputFeedback(Player player, ItemStack remaining, int inserted) {
        if (inserted > 0 && player.level() instanceof ServerLevel) {
            // Kept quiet for normal insertion; status is available via empty-hand right click.
        }
    }

    public boolean takeOutputTo(Player player) {
        ItemStack out = items.internalExtract(OUTPUT_SLOT, 64, false);
        if (out.isEmpty()) return false;
        if (!player.getInventory().add(out)) {
            player.drop(out, false);
        }
        setChanged();
        return true;
    }

    public void extractAllTo(Player player) {
        boolean moved = false;
        // upgrade cards are part of the machine's contents: leaving them behind meant
        // "take everything" silently kept (and later voided on break) four to nine cards
        for (int i = 0; i < upgrades.size(); i++) {
            ItemStack upgrade = upgrades.getStackInSlot(i);
            if (!upgrade.isEmpty()) {
                ItemStack taken = upgrade.copy();
                upgrades.setItemDirect(i, ItemStack.EMPTY);
                if (!player.getInventory().add(taken)) player.drop(taken, false);
                moved = true;
            }
        }
        if (moved) {
            // pulling capacity cards out has to shrink the buffers straight away
            refreshCapacity();
        }
        for (int i = 0; i <= OUTPUT_SLOT; i++) {
            ItemStack stack = items.internalExtract(i, 64, false);
            if (!stack.isEmpty()) {
                if (!player.getInventory().add(stack)) player.drop(stack, false);
                moved = true;
            }
        }
        if (moved) setChanged();
    }

    public void dropContents(Level level, BlockPos pos) {
        for (int i = 0; i < upgrades.size(); i++) {
            ItemStack upgrade = upgrades.getStackInSlot(i);
            if (!upgrade.isEmpty()) {
                Containers.dropItemStack(level, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, upgrade);
                upgrades.setItemDirect(i, ItemStack.EMPTY);
            }
        }
        for (int i = 0; i <= OUTPUT_SLOT; i++) {
            ItemStack stack = items.getStackInSlot(i);
            if (!stack.isEmpty()) {
                Containers.dropItemStack(level, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, stack);
                items.internalSet(i, ItemStack.EMPTY);
            }
        }
    }

    public void sendStatus(Player player) {
        Block block = getBlockState().getBlock();
        player.sendSystemMessage(Component.translatable("message.ae2lithography.status.header", block.getName()).withStyle(ChatFormatting.GOLD));
        MutableComponent kindLine = kind == MachineKind.CHEMICAL
                ? Component.translatable("message.ae2lithography.status.kind.chemical", tier)
                : standalone
                ? Component.translatable("message.ae2lithography.status.kind.station", tier)
                : Component.translatable("message.ae2lithography.status.kind.lithography", tier);
        player.sendSystemMessage(kindLine.withStyle(ChatFormatting.AQUA));
        if (standalone) {
            player.sendSystemMessage(Component.translatable("message.ae2lithography.status.bench",
                    station == null ? "" : Component.translatable("jei.ae2lithography.station." + station.id()))
                    .withStyle(ChatFormatting.GREEN));
        } else {
            player.sendSystemMessage(Component.translatable(formed
                            ? "message.ae2lithography.status.formed" : "message.ae2lithography.status.unformed")
                    .withStyle(formed ? ChatFormatting.GREEN : ChatFormatting.RED));
        }
        player.sendSystemMessage(Component.translatable("message.ae2lithography.status.energy", energy.getEnergyStored(), energy.getMaxEnergyStored()).withStyle(ChatFormatting.YELLOW));
        if (activeRecipe == null) {
            player.sendSystemMessage(Component.translatable("message.ae2lithography.status.idle").withStyle(ChatFormatting.GRAY));
        } else {
            player.sendSystemMessage(Component.translatable("message.ae2lithography.status.active", activeRecipeId, progress, activeTime()).withStyle(ChatFormatting.GREEN));
        }
        player.sendSystemMessage(Component.translatable("message.ae2lithography.status.inputs", describeInputItems()).withStyle(ChatFormatting.GRAY));
        player.sendSystemMessage(Component.translatable("message.ae2lithography.status.tanks", describeInputFluids()).withStyle(ChatFormatting.GRAY));
        if (kind == MachineKind.CHEMICAL) {
            player.sendSystemMessage(Component.translatable("message.ae2lithography.status.output_tank", describeOutputFluid()).withStyle(ChatFormatting.GRAY));
        } else {
            player.sendSystemMessage(Component.translatable("message.ae2lithography.status.output_slot", describeOutputItem()).withStyle(ChatFormatting.GRAY));
        }
        if (player.isShiftKeyDown()) {
            player.sendSystemMessage(Component.translatable("message.ae2lithography.manual_hint").withStyle(ChatFormatting.DARK_GRAY));
        }
    }

    private Component describeInputItems() {
        MutableComponent result = Component.empty();
        boolean first = true;
        for (int i = 0; i < INPUT_SLOTS; i++) {
            ItemStack stack = items.getStackInSlot(i);
            if (stack.isEmpty()) continue;
            if (!first) result = result.append(Component.literal(", "));
            result = result.append(Component.literal(stack.getHoverName().getString() + " x" + stack.getCount()));
            first = false;
        }
        return first ? Component.translatable("message.ae2lithography.status.empty") : result;
    }

    private Component describeInputFluids() {
        MutableComponent result = Component.empty();
        boolean first = true;
        for (FluidTank tank : inputTanks) {
            FluidStack fluid = tank.getFluid();
            if (fluid.isEmpty()) continue;
            if (!first) result = result.append(Component.literal(", "));
            result = result.append(Component.translatable("message.ae2lithography.status.fluid", fluid.getHoverName(), fluid.getAmount()));
            first = false;
        }
        return first ? Component.translatable("message.ae2lithography.status.empty") : result;
    }

    private Component describeOutputFluid() {
        FluidStack fluid = outputTank.getFluid();
        if (fluid.isEmpty()) return Component.translatable("message.ae2lithography.status.empty");
        return Component.translatable("message.ae2lithography.status.fluid", fluid.getHoverName(), fluid.getAmount());
    }

    private Component describeOutputItem() {
        ItemStack stack = items.getStackInSlot(OUTPUT_SLOT);
        if (stack.isEmpty()) return Component.translatable("message.ae2lithography.status.empty");
        return Component.literal(stack.getHoverName().getString() + " x" + stack.getCount());
    }

    // ------------------------------------------------------------------ persistence

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        tag.put("Inventory", items.serializeNBT(registries));
        ListTag tanks = new ListTag();
        for (FluidTank tank : inputTanks) {
            tanks.add(tank.writeToNBT(registries, new CompoundTag()));
        }
        tag.put("InputTanks", tanks);
        tag.put("OutputTank", outputTank.writeToNBT(registries, new CompoundTag()));
        tag.putInt("Energy", energy.getEnergyStored());
        tag.putBoolean("AutoEject", autoEjectEnabled);
        tag.putInt("Progress", progress);
        tag.putString("ActiveRecipe", activeRecipeId);
        tag.putInt("ActiveSets", activeSets);
        upgrades.writeToNBT(tag, "Upgrades", registries);
        CompoundTag sides = new CompoundTag();
        for (Direction dir : Direction.values()) {
            sides.putByte(dir.getName(), (byte) sideModes.get(dir).id);
        }
        tag.put("SideModes", sides);
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        if (tag.contains("Inventory")) {
            items.deserializeNBT(registries, tag.getCompound("Inventory"));
        }
        if (tag.contains("InputTanks", Tag.TAG_LIST)) {
            ListTag tanks = tag.getList("InputTanks", Tag.TAG_COMPOUND);
            for (int i = 0; i < TANK_COUNT && i < tanks.size(); i++) {
                inputTanks[i].readFromNBT(registries, tanks.getCompound(i));
            }
        }
        if (tag.contains("OutputTank", Tag.TAG_COMPOUND)) {
            outputTank.readFromNBT(registries, tag.getCompound("OutputTank"));
        }
        autoEjectEnabled = tag.getBoolean("AutoEject");
        progress = tag.getInt("Progress");
        activeRecipeId = tag.getString("ActiveRecipe");
        activeRecipe = null;
        activeResolved = false;
        activeSets = Math.max(1, tag.getInt("ActiveSets"));
        upgrades.readFromNBT(tag, "Upgrades", registries);
        if (tag.contains("SideModes", Tag.TAG_COMPOUND)) {
            CompoundTag sides = tag.getCompound("SideModes");
            for (Direction dir : Direction.values()) {
                if (sides.contains(dir.getName())) {
                    sideModes.put(dir, MachineSide.byId(sides.getByte(dir.getName())));
                }
            }
        }
        // capacity first, energy second: the other order clamped a buffer above the base
        // 100000 FE down to 100000 on every chunk reload, silently eating the stored energy
        refreshCapacity();
        energy.setEnergy(tag.getInt("Energy"));
    }
}
