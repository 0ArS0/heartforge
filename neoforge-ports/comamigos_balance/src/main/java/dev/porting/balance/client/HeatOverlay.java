package dev.porting.balance.client;

import com.mojang.blaze3d.systems.RenderSystem;
import dev.porting.balance.ComamigosBalance;
import dev.porting.balance.tier.ModItems;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.PostChain;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;

/**
 * "Ar Escaldante" on screen: a real heat-shimmer distortion (post-processing shader heat_haze.json) applied to the
 * finished world image, right before the HUD is drawn (so it also works on top of Iris shader packs). Rising, crossing
 * wave trains bend the picture like air over hot stone, stronger at the edges and the bottom; the strength grows with
 * the level and the meltdown (VI) adds a red pulse. If the shader cannot load, the effect simply turns itself off.
 */
public final class HeatOverlay {
    private HeatOverlay() {}

    private static final ResourceLocation POST = ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "shaders/post/heat_haze.json");
    private static final float[] STRENGTH = {0f, 0.55f, 0.85f, 1.2f, 1.65f, 2.15f, 2.8f};
    private static float shown = 0f;   // smoothed level: fades in when entering, out when leaving
    private static PostChain chain;
    private static int chainW = -1, chainH = -1;
    private static boolean broken = false;

    public static void register(IEventBus modBus) {
        modBus.addListener(RegisterGuiLayersEvent.class, e -> e.registerBelowAll(
                ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "nether_heat"), HeatOverlay::render));
    }

    private static void render(GuiGraphics g, DeltaTracker delta) {
        if (broken) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) return;
        MobEffectInstance fx = mc.player.getEffect(ModItems.NETHER_HEAT);
        float target = fx == null ? 0f : Math.min(6, fx.getAmplifier() + 1);
        shown += (target - shown) * 0.04f;
        if (shown < 0.03f) return;
        int lvl = Mth.clamp(Math.round(shown), 1, 6);
        float k = Math.min(1f, shown / lvl);
        float t = (mc.player.tickCount + delta.getGameTimeDeltaPartialTick(true)) / 20f;
        try {
            int w = mc.getWindow().getWidth(), h = mc.getWindow().getHeight();
            if (chain == null) {
                chain = new PostChain(mc.getTextureManager(), mc.getResourceManager(), mc.getMainRenderTarget(), POST);
                chainW = -1;
            }
            if (w != chainW || h != chainH) {
                chain.resize(w, h);
                chainW = w;
                chainH = h;
            }
            chain.setUniform("Strength", STRENGTH[lvl] * k);
            chain.setUniform("HeatTime", t);
            chain.setUniform("Meltdown", lvl >= 6 ? k : 0f);
            g.flush();
            RenderSystem.disableBlend();
            RenderSystem.disableDepthTest();
            RenderSystem.resetTextureMatrix();
            chain.process(delta.getGameTimeDeltaTicks());
            mc.getMainRenderTarget().bindWrite(true);
            RenderSystem.enableBlend();
            RenderSystem.defaultBlendFunc();
        } catch (Throwable ex) {
            broken = true; // never crash the game over a screen effect
            if (chain != null) {
                chain.close();
                chain = null;
            }
            mc.getMainRenderTarget().bindWrite(true);
            com.mojang.logging.LogUtils.getLogger().error("Heartforge: heat shimmer disabled", ex);
        }
    }
}
