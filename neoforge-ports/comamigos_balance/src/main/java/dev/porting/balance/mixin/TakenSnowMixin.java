package dev.porting.balance.mixin;

import dev.porting.balance.tier.TakenGifts;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.PowderSnowBlock;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Coração Caído with the heart of Skor: powder snow holds his feet. */
@Mixin(PowderSnowBlock.class)
public abstract class TakenSnowMixin {
    @Inject(method = "canEntityWalkOnPowderSnow", at = @At("HEAD"), cancellable = true)
    private static void hf$takenSnow(Entity e, CallbackInfoReturnable<Boolean> cir) {
        if (TakenGifts.lightOnSnow(e)) cir.setReturnValue(true);
    }
}
