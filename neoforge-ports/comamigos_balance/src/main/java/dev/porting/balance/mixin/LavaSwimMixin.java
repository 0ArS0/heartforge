package dev.porting.balance.mixin;

import dev.porting.balance.tier.LavaSwim;
import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.common.NeoForgeMod;
import net.neoforged.neoforge.fluids.FluidType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Lava answers "can this one swim in me?" with yes for a Demônio bearing Óleos de Magma; see {@link LavaSwim}. */
@Mixin(value = FluidType.class, remap = false)
public abstract class LavaSwimMixin {
    @Inject(method = "canSwim", at = @At("HEAD"), cancellable = true)
    private void hf$fiendSwims(Entity entity, CallbackInfoReturnable<Boolean> cir) {
        if ((Object) this == NeoForgeMod.LAVA_TYPE.value() && LavaSwim.swims(entity)) cir.setReturnValue(true);
    }
}
