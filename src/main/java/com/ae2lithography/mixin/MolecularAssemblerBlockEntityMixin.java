package com.ae2lithography.mixin;

import appeng.api.networking.IGrid;
import appeng.api.networking.energy.IEnergyService;
import appeng.blockentity.crafting.MolecularAssemblerBlockEntity;
import com.ae2lithography.event.LithoEnergy;
import net.minecraft.world.level.block.entity.BlockEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(value = MolecularAssemblerBlockEntity.class, remap = false)
public abstract class MolecularAssemblerBlockEntityMixin {
    @Redirect(method = "userPower", at = @At(value = "INVOKE",
            target = "Lappeng/api/networking/IGrid;getEnergyService()Lappeng/api/networking/energy/IEnergyService;"), remap = false)
    private IEnergyService ae2lithography$discountedEnergy(IGrid grid) {
        return LithoEnergy.discounted(grid.getEnergyService(), (BlockEntity) (Object) this);
    }
}
