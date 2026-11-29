package dev.porting.balance.mixin;

import dev.ghen.thirst.foundation.gui.RenderGuiEvent;
import dev.ghen.thirst.foundation.gui.ThirstBarRenderer;
import dev.porting.balance.tier.FireBody;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** No thirst bar for races made of fire (and no space left for it above the hunger bar). */
@Mixin(value = ThirstBarRenderer.class, remap = false)
public abstract class ThirstBarRendererMixin {
    @Inject(method = "onBeginRenderAir", at = @At("HEAD"), cancellable = true)
    private static void hf$fireBody(RenderGuiEvent.Pre event, CallbackInfo ci) {
        if (FireBody.clientFlag) ci.cancel();
    }
}
