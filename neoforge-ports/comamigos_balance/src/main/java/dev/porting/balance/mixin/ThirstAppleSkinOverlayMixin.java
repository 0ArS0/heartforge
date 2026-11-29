package dev.porting.balance.mixin;

import dev.porting.balance.tier.FireBody;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Thirst's AppleSkin layers (thirst saturation / exhaustion drawn over the hunger bar): none for races made of fire. */
@Pseudo
@Mixin(targets = {
        "dev.ghen.thirst.foundation.gui.appleskin.HUDOverlayHandler$SaturationOverlay",
        "dev.ghen.thirst.foundation.gui.appleskin.HUDOverlayHandler$ExhaustionOverlay"}, remap = false)
public abstract class ThirstAppleSkinOverlayMixin {
    @Inject(method = "render", at = @At("HEAD"), cancellable = true)
    private void hf$fireBody(Minecraft mc, Player player, GuiGraphics g, int a, int b, int c, int d, CallbackInfo ci) {
        if (FireBody.clientFlag) ci.cancel();
    }
}
