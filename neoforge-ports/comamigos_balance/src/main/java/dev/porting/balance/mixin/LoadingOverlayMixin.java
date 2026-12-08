package dev.porting.balance.mixin;

import dev.porting.balance.client.LoadingBanner;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.LoadingOverlay;
import net.minecraft.util.Mth;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Client: the Heartforge banner over the vanilla loading screen (resource reloads), same fade as vanilla. */
@Mixin(LoadingOverlay.class)
public abstract class LoadingOverlayMixin {
    @Shadow private float currentProgress;
    @Shadow private long fadeOutStart;
    @Shadow private long fadeInStart;
    @Shadow @Final private boolean fadeIn;

    @Inject(method = "render", at = @At("RETURN"))
    private void heartforge$banner(GuiGraphics g, int mouseX, int mouseY, float partialTick, CallbackInfo ci) {
        if ((Object) this instanceof net.neoforged.neoforge.client.loading.NeoForgeLoadingOverlay) return;
        long now = Util.getMillis();
        float out = fadeOutStart > -1L ? (now - fadeOutStart) / 1000f : -1f;
        float in = fadeInStart > -1L ? (now - fadeInStart) / 500f : -1f;
        float alpha = out >= 1f ? 1f - Mth.clamp(out - 1f, 0f, 1f) : (fadeIn ? Mth.clamp(in, 0f, 1f) : 1f);
        LoadingBanner.draw(g, dev.porting.balance.client.LoadingEta.progress(this, "recarga", currentProgress, fadeOutStart > -1L), alpha);
    }
}
