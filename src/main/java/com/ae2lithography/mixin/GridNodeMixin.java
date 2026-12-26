package com.ae2lithography.mixin;

import appeng.me.GridNode;
import com.ae2lithography.event.LithoUpgrades;
import net.minecraft.world.level.block.entity.BlockEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Discounts the idle AE power draw of every AE2 node hosted by an upgraded machine. */
@Mixin(value = GridNode.class, remap = false)
public abstract class GridNodeMixin {
    @Shadow(remap = false)
    public abstract Object getOwner();

    @Inject(method = "getIdlePowerUsage", at = @At("RETURN"), cancellable = true, remap = false)
    private void ae2lithography$discountIdlePower(CallbackInfoReturnable<Double> cir) {
        Object owner = this.getOwner();
        if (owner instanceof BlockEntity be && be.getLevel() != null) {
            double factor = LithoUpgrades.factorAt(be.getLevel(), be.getBlockPos());
            if (factor < 0.999D) {
                cir.setReturnValue(cir.getReturnValueD() * factor);
            }
        }
    }
}
