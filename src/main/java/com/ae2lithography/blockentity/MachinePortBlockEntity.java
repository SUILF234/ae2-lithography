package com.ae2lithography.blockentity;

import com.ae2lithography.block.MachinePortBlock;
import com.ae2lithography.block.PortKind;
import com.ae2lithography.registry.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.energy.IEnergyStorage;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.items.IItemHandler;
import org.jetbrains.annotations.Nullable;

import java.util.Objects;

/**
 * A structural port. It stores the controller position and exposes a directional
 * view of the controller's inventory / tanks through block capabilities.
 */
public class MachinePortBlockEntity extends BlockEntity {
    @Nullable
    private BlockPos masterPos;

    private final IItemHandler itemView = new IItemHandler() {
        @Override
        public int getSlots() {
            return kind() == PortKind.OUTPUT ? 1 : ProcessMachineBlockEntity.INPUT_SLOTS;
        }

        @Override
        public ItemStack getStackInSlot(int slot) {
            ProcessMachineBlockEntity master = master();
            if (master == null) {
                return ItemStack.EMPTY;
            }
            if (kind() == PortKind.OUTPUT) {
                return slot == 0 ? master.items().getStackInSlot(ProcessMachineBlockEntity.OUTPUT_SLOT) : ItemStack.EMPTY;
            }
            return slot >= 0 && slot < ProcessMachineBlockEntity.INPUT_SLOTS
                    ? master.items().getStackInSlot(slot) : ItemStack.EMPTY;
        }

        @Override
        public ItemStack insertItem(int slot, ItemStack stack, boolean simulate) {
            if (kind() == PortKind.OUTPUT || stack.isEmpty()) {
                return stack;
            }
            ProcessMachineBlockEntity master = master();
            if (master == null || slot < 0 || slot >= ProcessMachineBlockEntity.INPUT_SLOTS) {
                return stack;
            }
            ItemStack remaining = master.items().insertItem(slot, stack, simulate);
            if (!simulate && remaining.getCount() != stack.getCount()) {
                master.setChanged();
            }
            return remaining;
        }

        @Override
        public ItemStack extractItem(int slot, int amount, boolean simulate) {
            if (kind() != PortKind.OUTPUT || amount <= 0) {
                return ItemStack.EMPTY;
            }
            ProcessMachineBlockEntity master = master();
            if (master == null) {
                return ItemStack.EMPTY;
            }
            return master.items().internalExtract(ProcessMachineBlockEntity.OUTPUT_SLOT, amount, simulate);
        }

        @Override
        public int getSlotLimit(int slot) {
            return 64;
        }

        @Override
        public boolean isItemValid(int slot, ItemStack stack) {
            return kind() != PortKind.OUTPUT && slot >= 0 && slot < ProcessMachineBlockEntity.INPUT_SLOTS;
        }
    };

    private final IFluidHandler fluidView = new IFluidHandler() {
        @Override
        public int getTanks() {
            return kind() == PortKind.OUTPUT ? 1 : ProcessMachineBlockEntity.TANK_COUNT;
        }

        @Override
        public FluidStack getFluidInTank(int tank) {
            ProcessMachineBlockEntity master = master();
            if (master == null) {
                return FluidStack.EMPTY;
            }
            if (kind() == PortKind.OUTPUT) {
                return tank == 0 ? master.outputTank().getFluid() : FluidStack.EMPTY;
            }
            return tank >= 0 && tank < ProcessMachineBlockEntity.TANK_COUNT
                    ? master.inputTank(tank).getFluid() : FluidStack.EMPTY;
        }

        @Override
        public int getTankCapacity(int tank) {
            // Report the master's live capacity so capacity upgrades are visible to pipes:
            // a static value here made external tanks stop filling at the un-upgraded size.
            ProcessMachineBlockEntity master = master();
            if (master == null) {
                return ProcessMachineBlockEntity.TANK_CAPACITY;
            }
            if (kind() == PortKind.OUTPUT) {
                return master.outputTank().getCapacity();
            }
            return tank >= 0 && tank < ProcessMachineBlockEntity.TANK_COUNT
                    ? master.inputTank(tank).getCapacity() : ProcessMachineBlockEntity.TANK_CAPACITY;
        }

        @Override
        public boolean isFluidValid(int tank, FluidStack stack) {
            return kind() != PortKind.OUTPUT && tank >= 0 && tank < ProcessMachineBlockEntity.TANK_COUNT;
        }

        @Override
        public int fill(FluidStack resource, FluidAction action) {
            if (kind() == PortKind.OUTPUT || resource.isEmpty()) {
                return 0;
            }
            ProcessMachineBlockEntity master = master();
            if (master == null) {
                return 0;
            }
            int filled = 0;
            FluidStack remaining = resource.copy();
            for (int i = 0; i < ProcessMachineBlockEntity.TANK_COUNT && !remaining.isEmpty(); i++) {
                int part = master.inputTank(i).fill(remaining, action);
                filled += part;
                remaining.shrink(part);
            }
            return filled;
        }

        @Override
        public FluidStack drain(FluidStack resource, FluidAction action) {
            if (kind() != PortKind.OUTPUT || resource.isEmpty()) {
                return FluidStack.EMPTY;
            }
            ProcessMachineBlockEntity master = master();
            return master == null ? FluidStack.EMPTY : master.outputTank().drain(resource, action);
        }

        @Override
        public FluidStack drain(int maxDrain, FluidAction action) {
            if (kind() != PortKind.OUTPUT || maxDrain <= 0) {
                return FluidStack.EMPTY;
            }
            ProcessMachineBlockEntity master = master();
            return master == null ? FluidStack.EMPTY : master.outputTank().drain(maxDrain, action);
        }
    };

    private final IEnergyStorage energyView = new IEnergyStorage() {
        @Override
        public int receiveEnergy(int maxReceive, boolean simulate) {
            ProcessMachineBlockEntity master = master();
            return master == null ? 0 : master.energy().receiveEnergy(maxReceive, simulate);
        }

        @Override
        public int extractEnergy(int maxExtract, boolean simulate) {
            return 0;
        }

        @Override
        public int getEnergyStored() {
            ProcessMachineBlockEntity master = master();
            return master == null ? 0 : master.energy().getEnergyStored();
        }

        @Override
        public int getMaxEnergyStored() {
            ProcessMachineBlockEntity master = master();
            return master == null ? 0 : master.energy().getMaxEnergyStored();
        }

        @Override
        public boolean canExtract() {
            return false;
        }

        @Override
        public boolean canReceive() {
            return true;
        }
    };

    public MachinePortBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlocks.PORT_BE.get(), pos, state);
    }

    public PortKind kind() {
        return getBlockState().getBlock() instanceof MachinePortBlock port ? port.kind() : PortKind.ITEM_INPUT;
    }

    public void setMaster(@Nullable BlockPos pos) {
        if (!Objects.equals(masterPos, pos)) {
            this.masterPos = pos;
            setChanged();
        }
    }

    @Nullable
    public BlockPos masterPos() {
        return masterPos;
    }

    /** Returns the formed controller, or null when the multiblock is not assembled. */
    @Nullable
    public ProcessMachineBlockEntity master() {
        if (masterPos == null || level == null) {
            return null;
        }
        if (level.getBlockEntity(masterPos) instanceof ProcessMachineBlockEntity controller && controller.formed()) {
            return controller;
        }
        return null;
    }

    public IItemHandler itemHandler() {
        return itemView;
    }

    public IFluidHandler fluidHandler() {
        return fluidView;
    }

    public IEnergyStorage energyHandler() {
        return energyView;
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        if (masterPos != null) {
            tag.putLong("Master", masterPos.asLong());
        }
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        masterPos = tag.contains("Master") ? BlockPos.of(tag.getLong("Master")) : null;
    }
}
