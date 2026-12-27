package dev.porting.balance.mixin;

import dev.porting.balance.client.LineageHud;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The lineage screen covers the whole window: the world behind it is not drawn while it is open. */
@Mixin(GameRenderer.class)
public abstract class LineageCoverMixin {
    @Inject(method = "renderLevel(Lnet/minecraft/client/DeltaTracker;)V", at = @At("HEAD"), cancellable = true, require = 0)
    private void hf$covered(DeltaTracker delta, CallbackInfo ci) {
        if (LineageHud.covers()) ci.cancel();
    }
}
