package com.ae2lithography.capability;

import com.ae2lithography.block.MachineSide;

import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.energy.IEnergyStorage;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.items.IItemHandler;

/**
 * Capability views that honour the per-face configuration of a machine, mirroring how
 * Mekanism restricts each side of its machines to input, output, both or none.
 */
public final class SidedHandlers {
    private SidedHandlers() {
    }

    public static IItemHandler items(IItemHandler delegate, MachineSide mode) {
        if (mode == MachineSide.BOTH) {
            return delegate;
        }
        boolean insert = mode.allowsInsert();
        boolean extract = mode.allowsExtract();
        return new IItemHandler() {
            @Override
            public int getSlots() {
                return delegate.getSlots();
            }

            @Override
            public ItemStack getStackInSlot(int slot) {
                return delegate.getStackInSlot(slot);
            }

            @Override
            public ItemStack insertItem(int slot, ItemStack stack, boolean simulate) {
                return insert ? delegate.insertItem(slot, stack, simulate) : stack;
            }

            @Override
            public ItemStack extractItem(int slot, int amount, boolean simulate) {
                return extract ? delegate.extractItem(slot, amount, simulate) : ItemStack.EMPTY;
            }

            @Override
            public int getSlotLimit(int slot) {
                return delegate.getSlotLimit(slot);
            }

            @Override
            public boolean isItemValid(int slot, ItemStack stack) {
                return insert && delegate.isItemValid(slot, stack);
            }
        };
    }

    public static IFluidHandler fluids(IFluidHandler delegate, MachineSide mode) {
        if (mode == MachineSide.BOTH) {
            return delegate;
        }
        boolean fill = mode.allowsInsert();
        boolean drain = mode.allowsExtract();
        return new IFluidHandler() {
            @Override
            public int getTanks() {
                return delegate.getTanks();
            }

            @Override
            public FluidStack getFluidInTank(int tank) {
                return delegate.getFluidInTank(tank);
            }

            @Override
            public int getTankCapacity(int tank) {
                return delegate.getTankCapacity(tank);
            }

            @Override
            public boolean isFluidValid(int tank, FluidStack stack) {
                return fill && delegate.isFluidValid(tank, stack);
            }

            @Override
            public int fill(FluidStack resource, FluidAction action) {
                return fill ? delegate.fill(resource, action) : 0;
            }

            @Override
            public FluidStack drain(FluidStack resource, FluidAction action) {
                return drain ? delegate.drain(resource, action) : FluidStack.EMPTY;
            }

            @Override
            public FluidStack drain(int maxDrain, FluidAction action) {
                return drain ? delegate.drain(maxDrain, action) : FluidStack.EMPTY;
            }
        };
    }

    public static IEnergyStorage energy(IEnergyStorage delegate, MachineSide mode) {
        if (mode == MachineSide.BOTH) {
            return delegate;
        }
        boolean receive = mode.allowsInsert();
        boolean extract = mode.allowsExtract();
        return new IEnergyStorage() {
            @Override
            public int receiveEnergy(int maxReceive, boolean simulate) {
                return receive ? delegate.receiveEnergy(maxReceive, simulate) : 0;
            }

            @Override
            public int extractEnergy(int maxExtract, boolean simulate) {
                return extract ? delegate.extractEnergy(maxExtract, simulate) : 0;
            }

            @Override
            public int getEnergyStored() {
                return delegate.getEnergyStored();
            }

            @Override
            public int getMaxEnergyStored() {
                return delegate.getMaxEnergyStored();
            }

            @Override
            public boolean canExtract() {
                return extract;
            }

            @Override
            public boolean canReceive() {
                return receive;
            }
        };
    }
}
