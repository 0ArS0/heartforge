package dev.porting.balance.mixin;

import dev.porting.balance.client.LoadingBanner;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.loading.NeoForgeLoadingOverlay;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Client: the Heartforge banner over NeoForge's startup loading screen. */
@Mixin(NeoForgeLoadingOverlay.class)
public abstract class NeoForgeLoadingOverlayMixin {
    @Shadow private float currentProgress;
    @Shadow private long fadeOutStart;

    @Inject(method = "render", at = @At("RETURN"))
    private void heartforge$banner(GuiGraphics g, int mouseX, int mouseY, float partialTick, CallbackInfo ci) {
        float alpha = fadeOutStart > -1L ? 1f - Mth.clamp((Util.getMillis() - fadeOutStart) / 1000f, 0f, 1f) : 1f;
        LoadingBanner.drawWithGuiProjection(g, dev.porting.balance.client.LoadingEta.progress(this, "inicio", currentProgress, fadeOutStart > -1L), alpha);
    }
}
