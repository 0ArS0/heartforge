package dev.porting.balance.mixin;

import com.cyberday1.neoorigins.client.BarFxManager;
import com.cyberday1.neoorigins.client.ResourceHudOverlay;
import dev.porting.balance.tier.TierData;
import dev.porting.balance.tier.TierSync;
import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Autômato "Núcleo" bar (max 300): the part above the current capacity (150 at Tier I, growing with the tier) is drawn
 * as locked - dark, with diagonal hatching and a bright divider where the capacity ends.
 * The bar is recognised by its colour (#E0A030) and max (300), the only resource bar with both.
 */
@Mixin(value = ResourceHudOverlay.class, remap = false)
public abstract class ResourceHudOverlayMixin {
    @Unique private static final int HF_CORE_COLOR = 0xE0A030, HF_CORE_MAX = 300;

    @Inject(method = "renderFramedBar", at = @At("RETURN"))
    private static void hf$lockedFramed(GuiGraphics g, BarFxManager.BarFx fx, int x, int y, float fraction, int tint, int tintEnd,
                                        int color, int min, int max, double a, double b, CallbackInfo ci) {
        if ((color & 0xFFFFFF) != HF_CORE_COLOR || max != HF_CORE_MAX || fx == null) return;
        hf$drawLocked(g, x + 1, y + 1, fx.frameW() - 2, fx.frameH() - 2, max);
    }

    @Inject(method = "renderAnimatedBar", at = @At("RETURN"))
    private static void hf$lockedAnimated(GuiGraphics g, BarFxManager.BarFx fx, int x, int y, int filled, int tint, int min, int max,
                                          double a, CallbackInfo ci) {
        if ((tint & 0xFFFFFF) != HF_CORE_COLOR || max != HF_CORE_MAX || fx == null) return;
        int h = fx.tileH() > 0 ? fx.tileH() : 10;
        hf$drawLocked(g, x, y, 60, h, max);
    }

    @Unique
    private static void hf$drawLocked(GuiGraphics g, int ix, int iy, int iw, int ih, int max) {
        if (iw <= 0 || ih <= 0) return;
        int tier = TierSync.known();
        int cap = 150 + Math.round((tier - 1) * 150f / (TierData.MAX - 1));   // same as AutomatonCore.capacity
        if (cap >= max) return;
        int lx = ix + Math.round(iw * (float) cap / max);
        int rx = ix + iw;
        g.fill(lx, iy, rx, iy + ih, 0xC8181418);                     // locked: dark
        for (int k = -ih; k < rx - lx; k += 3) {                     // diagonal hatching
            for (int j = 0; j < ih; j++) {
                int px = lx + k + j;
                if (px >= lx && px < rx) g.fill(px, iy + ih - 1 - j, px + 1, iy + ih - j, 0x50B8B0A8);
            }
        }
        g.fill(lx, iy - 1, lx + 1, iy + ih + 1, 0xFFD8D0C0);            // where the capacity ends
    }
}
