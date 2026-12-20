package dev.porting.balance.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Corner map: two more steps out past its furthest zoom (2 and 4 blocks per pixel), on the same zoom keys. */
@Pseudo
@Mixin(targets = "cc.cassian.immersiveminimaps.overlay.MinimapOverlay", remap = false)
public abstract class MinimapFarZoomMixin {
    @Shadow(remap = false) private Integer guiScale;
    @Unique private int hf$far;
    @Unique private static final int HF_FAR_MAX = 2;

    @Inject(method = "getScaleFactor", at = @At("RETURN"), cancellable = true, require = 0)
    private void hf$farScale(CallbackInfoReturnable<Float> cir) {
        if (hf$far > 0) cir.setReturnValue(cir.getReturnValueF() / (1 << hf$far));
    }

    @Inject(method = "zoomOut", at = @At("HEAD"), cancellable = true, require = 0)
    private void hf$farOut(CallbackInfo ci) {
        if (guiScale != null && guiScale <= 1 && hf$far < HF_FAR_MAX) {
            hf$far++;
            ci.cancel();
        }
    }

    @Inject(method = "zoomIn", at = @At("HEAD"), cancellable = true, require = 0)
    private void hf$farIn(CallbackInfo ci) {
        if (hf$far > 0) {
            hf$far--;
            ci.cancel();
        }
    }
}
