package dev.porting.balance.client;

import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.LoadingOverlay;
import org.lwjgl.opengl.GL11;

/**
 * Client: keeps the loading bar moving through the long stretches where the game does one big job on the render
 * thread and draws nothing. Measured 2026-12-08 (stack samples every 2 s): about a minute building entity models
 * (Entity Model Features parsing animations, inside EntityModelSet.bakeLayer) and ~15 s computing block shapes
 * (BlockStateBase.initCache). Both run in small pieces; between pieces we draw the banner and bar again, at most
 * ten times a second, so the cost is a few frames per second of a load that takes minutes.
 */
public final class LoadingPump {
    private LoadingPump() {}

    private static long last;
    private static boolean inside;
    private static boolean failed;

    /** Called between pieces of slow work. Does nothing unless a loading screen is up and we are on the render thread. */
    public static void tick() {
        if (failed || inside || !LoadingEta.timed()) return;   // first start on this PC: the old way, nothing extra
        long now = System.nanoTime();
        if (now - last < 100_000_000L) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc == null || !RenderSystem.isOnRenderThread() || !(mc.getOverlay() instanceof LoadingOverlay overlay)) return;
        last = now;
        inside = true;
        try {
            boolean startup = overlay instanceof net.neoforged.neoforge.client.loading.NeoForgeLoadingOverlay;
            float p = LoadingEta.progress(overlay, startup ? "inicio" : "recarga", LoadingEta.lastShown(), false);
            // whatever the interrupted job left bound or tinted must not leak into our frame (one frame came out
            // without the banner on 2026-12-08)
            RenderSystem.activeTexture(org.lwjgl.opengl.GL13.GL_TEXTURE0);
            RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
            RenderSystem.enableBlend();
            RenderSystem.defaultBlendFunc();
            RenderTarget target = mc.getMainRenderTarget();
            target.bindWrite(true);
            RenderSystem.clearColor(0f, 0f, 0f, 1f);
            RenderSystem.clear(GL11.GL_COLOR_BUFFER_BIT | GL11.GL_DEPTH_BUFFER_BIT, Minecraft.ON_OSX);
            GuiGraphics g = new GuiGraphics(mc, mc.renderBuffers().bufferSource());
            LoadingBanner.drawWithGuiProjection(g, p, 1f);
            g.flush();
            target.unbindWrite();
            target.blitToScreen(mc.getWindow().getWidth(), mc.getWindow().getHeight());
            mc.getWindow().updateDisplay();
            RenderSystem.disableBlend();
        } catch (Throwable t) {
            failed = true;   // never risk the load: one failure and we stop drawing extra frames for this session
            org.slf4j.LoggerFactory.getLogger("heartforge").warn("Loading bar pump disabled: {}", t.toString());
        } finally {
            inside = false;
        }
    }
}
