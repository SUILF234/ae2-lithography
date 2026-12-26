package com.ae2lithography.event;

import appeng.api.config.Actionable;
import appeng.api.config.PowerMultiplier;
import appeng.api.networking.IGrid;
import appeng.api.networking.IGridNode;
import appeng.api.networking.energy.IEnergyService;
import appeng.api.networking.events.GridPowerIdleChange;
import appeng.me.helpers.IGridConnectedBlockEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;

/** Discounted, read-only view of an AE2 grid energy service for a specific upgraded machine. */
public final class LithoEnergy {
    private LithoEnergy() {}

    public static IEnergyService discounted(IEnergyService delegate, BlockEntity machine) {
        if (machine == null || machine.getLevel() == null) {
            return delegate;
        }
        double factor = LithoUpgrades.factorAt(machine.getLevel(), machine.getBlockPos());
        if (factor >= 0.999D) {
            return delegate;
        }
        return new DiscountedEnergyService(delegate, factor);
    }

    /** Re-posts the idle power change event so AE2 recalculates the grid drain immediately. */
    public static void refreshIdleDraw(Level level, BlockPos pos) {
        if (level == null) return;
        if (level.getBlockEntity(pos) instanceof IGridConnectedBlockEntity host) {
            IGridNode node = host.getMainNode().getNode();
            if (node != null) {
                IGrid grid = node.getGrid();
                if (grid != null) {
                    grid.postEvent(new GridPowerIdleChange(node));
                }
            }
        }
    }

    public static final class DiscountedEnergyService implements IEnergyService {
        private final IEnergyService delegate;
        private final double factor;

        public DiscountedEnergyService(IEnergyService delegate, double factor) {
            this.delegate = delegate;
            this.factor = factor;
        }

        @Override
        public double extractAEPower(double amt, Actionable mode, PowerMultiplier usePowerMultiplier) {
            if (amt <= 0.0D) return 0.0D;
            double realExtracted = delegate.extractAEPower(amt * factor, mode, usePowerMultiplier);
            return Math.min(amt, realExtracted / factor);
        }

        @Override public double getIdlePowerUsage() { return delegate.getIdlePowerUsage(); }
        @Override public double getChannelPowerUsage() { return delegate.getChannelPowerUsage(); }
        @Override public double getAvgPowerUsage() { return delegate.getAvgPowerUsage(); }
        @Override public double getAvgPowerInjection() { return delegate.getAvgPowerInjection(); }
        @Override public boolean isNetworkPowered() { return delegate.isNetworkPowered(); }
        @Override public double injectPower(double amt, Actionable mode) { return delegate.injectPower(amt, mode); }
        @Override public double getStoredPower() { return delegate.getStoredPower(); }
        @Override public double getMaxStoredPower() { return delegate.getMaxStoredPower(); }
        @Override public double getEnergyDemand(double maxRequired) { return delegate.getEnergyDemand(maxRequired); }
    }
}
