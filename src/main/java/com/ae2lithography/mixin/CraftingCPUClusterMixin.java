package com.ae2lithography.mixin;

import appeng.me.cluster.implementations.CraftingCPUCluster;
import com.ae2lithography.event.LithoUpgrades;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Applies the lithography crafting core speed multiplier on top of the co-processor count.
 * Untouched AE2 CPUs report a factor of 1.0 and keep their native behaviour.
 */
@Mixin(CraftingCPUCluster.class)
public abstract class CraftingCPUClusterMixin {

    @Inject(method = "getCoProcessors", at = @At("RETURN"), cancellable = true, remap = false)
    private void litho$boostCoProcessors(CallbackInfoReturnable<Integer> cir) {
        int base = cir.getReturnValue();
        if (base <= 0) {
            return;
        }
        double factor = LithoUpgrades.speedFactorOf((CraftingCPUCluster) (Object) this);
        if (factor <= 1.0001D) {
            return;
        }
        int boosted = (int) Math.max(base, Math.round(base * factor));
        if (boosted != base) {
            cir.setReturnValue(boosted);
        }
    }
}
