package dev.porting.balance.mixin;

import fuzs.fantasticwings.client.animator.AnimatorInsectoid;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Fantastic Wings insect wings (client): FW has no insect glide pose, beginGlide just starts the 1.2 lift flapping.
 * While gliding the wings now hold still at the level point of the cycle (sin = 0, i.e. the -42 degree spread);
 * any other state (lift, idle, fall, land) restores FW's flapping as usual.
 */
@Mixin(value = AnimatorInsectoid.class, remap = false)
public abstract class AnimatorInsectoidMixin {
    @Shadow private float targetFlapRate;
    @Shadow private float flapRate;
    @Shadow private float prevFlapCycle;
    @Shadow private float flapCycle;
    @Unique private boolean hf$gliding;

    @Inject(method = "beginGlide", at = @At("HEAD"), cancellable = true, require = 0)
    private void hf$glide(CallbackInfo ci) {
        hf$gliding = true;
        ci.cancel();
    }

    @Inject(method = {"beginLift", "beginIdle", "beginFall"}, at = @At("HEAD"), require = 0)
    private void hf$endGlide(CallbackInfo ci) {
        hf$gliding = false;
    }

    @Inject(method = "update", at = @At("HEAD"), cancellable = true, require = 0)
    private void hf$holdLevel(CallbackInfo ci) {
        if (!hf$gliding) return;
        float level = (float) (Math.round(flapCycle / Math.PI) * Math.PI);   // nearest sin = 0 point of the cycle
        flapCycle = level;
        prevFlapCycle = level;
        flapRate = 0.0f;
        ci.cancel();
    }
}
