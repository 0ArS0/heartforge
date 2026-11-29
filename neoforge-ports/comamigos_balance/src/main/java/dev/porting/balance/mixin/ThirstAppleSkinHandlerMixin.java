package dev.porting.balance.mixin;

import dev.porting.balance.tier.FireBody;
import net.minecraft.client.gui.Gui;
import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Thirst's own AppleSkin-style overlays (thirst preview and exhaustion): none for races made of fire. */
@Pseudo
@Mixin(targets = "dev.ghen.thirst.foundation.gui.appleskin.HUDOverlayHandler", remap = false)
public abstract class ThirstAppleSkinHandlerMixin {
    @Inject(method = "renderThirstOverlay", at = @At("HEAD"), cancellable = true)
    private static void hf$noThirstOverlay(GuiGraphics g, CallbackInfo ci) {
        if (FireBody.clientFlag) ci.cancel();
    }

    @Inject(method = "renderExhaustion", at = @At("HEAD"), cancellable = true)
    private static void hf$noExhaustion(Gui gui, GuiGraphics g, CallbackInfo ci) {
        if (FireBody.clientFlag) ci.cancel();
    }
}
