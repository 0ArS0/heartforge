package dev.porting.balance.mixin;

import net.minecraft.world.level.levelgen.synth.SimplexNoise;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Fantastic Wings avian glide pose (client): the wings stay fully open, still and level while gliding.
 * FW's GlideMovement swings the wings with sin(flapCycle) * 5 around -14, advances flapCycle by 0.045 per tick and
 * ruffles the feathers with simplex noise. Here: sin -> 0 (constant -14 * weight spread), no flapCycle advance, no noise.
 * Lift / flap / idle / land / fall movements are untouched.
 */
@Mixin(targets = "fuzs.fantasticwings.client.animator.AnimatorAvian$GlideMovement", remap = false)
public abstract class GlideMovementMixin {
    @Redirect(method = "getWingRotation", require = 0, at = @At(value = "INVOKE", target = "Ljava/lang/Math;sin(D)D"))
    private double hf$levelWing(double flapTime) {
        return 0.0;
    }

    @Redirect(method = "getFeatherRotation", require = 0, at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/levelgen/synth/SimplexNoise;getValue(DD)D"))
    private double hf$stillFeathers(SimplexNoise noise, double x, double y) {
        return 0.0;
    }

    @Inject(method = "update", at = @At("HEAD"), cancellable = true, require = 0)
    private void hf$noFlap(CallbackInfoReturnable<Float> cir) {
        cir.setReturnValue(0.0f);   // flapCycle does not advance, the noise clock does not tick
    }
}
