package dev.porting.balance.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * World map: the wheel stops at one block per screen pixel. Here three more steps out are added (2, 4 and 8 blocks per
 * pixel). Only what was already charted is drawn, so nothing new is revealed; it is the same map seen from further away.
 */
@Pseudo
@Mixin(targets = "garden.hestia.hoofprint.HoofprintScreen", remap = false)
public abstract class WorldMapFarZoomMixin {
    @Shadow(remap = false) private int guiScale;
    @Unique private int hf$far;
    @Unique private static final int HF_FAR_MAX = 3;

    @Inject(method = "getScaleFactor", at = @At("RETURN"), cancellable = true, require = 0)
    private void hf$farScale(CallbackInfoReturnable<Float> cir) {
        if (hf$far > 0) cir.setReturnValue(cir.getReturnValueF() / (1 << hf$far));
    }

    @Inject(method = {"mouseScrolled", "method_25401"}, at = @At("HEAD"), cancellable = true, require = 0)
    private void hf$farScroll(double x, double y, double horizontal, double vertical, CallbackInfoReturnable<Boolean> cir) {
        if (vertical <= -1.0 && guiScale <= 1 && hf$far < HF_FAR_MAX) {
            hf$far++;
            cir.setReturnValue(true);
        } else if (vertical >= 1.0 && hf$far > 0) {
            hf$far--;
            cir.setReturnValue(true);
        }
    }
}
