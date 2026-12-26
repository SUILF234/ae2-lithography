package com.ae2lithography.mixin;

import appeng.api.config.Actionable;
import appeng.blockentity.powersink.AEBasePoweredBlockEntity;
import com.ae2lithography.event.LithoUpgrades;
import net.minecraft.world.level.block.entity.BlockEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Applies the lithography board discount to AE2 machines without slowing them down:
 * the machine still receives full "virtual" AE power for its logic, while only a
 * fraction of real stored AE is consumed.
 */
@Mixin(value = AEBasePoweredBlockEntity.class, remap = false)
public abstract class AEBasePoweredBlockEntityMixin {
    @Shadow(remap = false)
    public abstract double getInternalCurrentPower();

    @Shadow(remap = false)
    public abstract void setInternalCurrentPower(double internalCurrentPower);

    @Inject(method = "extractAEPower(DLappeng/api/config/Actionable;)D", at = @At("HEAD"), cancellable = true, remap = false)
    private void ae2lithography$discountAEPower(double amount, Actionable mode, CallbackInfoReturnable<Double> cir) {
        BlockEntity self = (BlockEntity) (Object) this;
        if (self.getLevel() == null || amount <= 0.0D) {
            return;
        }
        double factor = LithoUpgrades.factorAt(self.getLevel(), self.getBlockPos());
        if (factor >= 0.999D) {
            return;
        }
        double realRequest = amount * factor;
        double stored = this.getInternalCurrentPower();
        double realExtracted = Math.min(stored, realRequest);
        if (mode == Actionable.MODULATE && realExtracted > 0.0D) {
            this.setInternalCurrentPower(stored - realExtracted);
        }
        double virtualExtracted = realExtracted / factor;
        cir.setReturnValue(Math.min(amount, virtualExtracted));
    }
}
