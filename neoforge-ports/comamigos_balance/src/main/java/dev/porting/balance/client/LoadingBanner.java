package dev.porting.balance.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import dev.porting.balance.ComamigosBalance;
import java.io.InputStream;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/**
 * Client: draws the Heartforge banner over the loading screens (startup + resource reloads) with a progress bar.
 * The PNG is read straight from the mod jar, because the loading screen shows up before resource packs are loaded.
 */
public final class LoadingBanner {
    private LoadingBanner() {}

    private static final String PATH = "/assets/comamigos_balance/textures/gui/loading_banner.png";
    private static final ResourceLocation TEX = ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "dynamic/loading_banner");
    private static boolean tried;
    private static boolean ok;
    private static int texW, texH;

    private static boolean ensure() {
        if (tried) return ok;
        tried = true;
        try (InputStream in = LoadingBanner.class.getResourceAsStream(PATH)) {
            if (in == null) return false;
            NativeImage img = NativeImage.read(in);
            texW = img.getWidth();
            texH = img.getHeight();
            Minecraft.getInstance().getTextureManager().register(TEX, new DynamicTexture(img));
            ok = true;
        } catch (Exception e) {
            org.slf4j.LoggerFactory.getLogger("heartforge").warn("Could not load the loading banner: {}", e.toString());
        }
        return ok;
    }

    /**
     * NeoForge's startup overlay leaves its own projection (setOrtho for its framebuffer quad) and an identity model-view.
     * Draw with the standard GUI projection instead, flush right away, then put the previous state back.
     */
    public static void drawWithGuiProjection(GuiGraphics g, float progress, float alpha) {
        if (alpha <= 0.01f || !ensure()) return;
        com.mojang.blaze3d.platform.Window win = Minecraft.getInstance().getWindow();
        org.joml.Matrix4f oldProj = new org.joml.Matrix4f(RenderSystem.getProjectionMatrix());
        com.mojang.blaze3d.vertex.VertexSorting oldSort = RenderSystem.getVertexSorting();
        RenderSystem.viewport(0, 0, win.getWidth(), win.getHeight());
        RenderSystem.setProjectionMatrix(new org.joml.Matrix4f().setOrtho(0f, (float) (win.getWidth() / win.getGuiScale()),
                (float) (win.getHeight() / win.getGuiScale()), 0f, 1000f, 21000f), com.mojang.blaze3d.vertex.VertexSorting.ORTHOGRAPHIC_Z);
        org.joml.Matrix4fStack mv = RenderSystem.getModelViewStack();
        mv.pushMatrix();
        mv.translation(0f, 0f, -11000f);
        RenderSystem.applyModelViewMatrix();
        RenderSystem.disableDepthTest();
        draw(g, progress, alpha);
        g.flush();
        RenderSystem.enableDepthTest();
        mv.popMatrix();
        RenderSystem.applyModelViewMatrix();
        RenderSystem.setProjectionMatrix(oldProj, oldSort);
    }

    /**
     * Whole banner, never cropped (it is a wide 2.5:1 piece with characters at both edges), centred; the leftover space
     * gets a gradient in the banner's own night-sky / ember tones. Progress bar on top, everything faded by {@code alpha}.
     */
    public static void draw(GuiGraphics g, float progress, float alpha) {
        if (alpha <= 0.01f || !ensure()) return;
        ResourceLocation tex = TEX;
        int tw = texW, th = texH;
        int w = g.guiWidth(), h = g.guiHeight();
        float scale = Math.min((float) w / tw, (float) h / th);
        int dw = Mth.ceil(tw * scale), dh = Mth.ceil(th * scale);
        int x = (w - dw) / 2, y = (h - dh) / 2;
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        int fade = Mth.clamp((int) (alpha * 255), 0, 255) << 24;
        g.fillGradient(0, 0, w, h, fade | 0x090C18, fade | 0x22120F);
        g.setColor(1f, 1f, 1f, alpha);
        g.blit(tex, x, y, dw, dh, 0f, 0f, tw, th, tw, th);
        g.setColor(1f, 1f, 1f, 1f);
        // progress bar near the bottom
        int bw = Math.min(w - 40, Math.max(160, w / 2)), bh = 6;
        int bx = (w - bw) / 2, by = h - Math.max(24, h / 12);
        int a = Mth.clamp(Math.round(alpha * 255), 0, 255);
        g.fill(bx - 2, by - 2, bx + bw + 2, by + bh + 2, (Math.round(a * 0.75f) << 24) | 0x1A0F08);
        g.fill(bx, by, bx + Math.round(bw * Mth.clamp(progress, 0f, 1f)), by + bh, (a << 24) | 0xE8A33C);
        g.fill(bx, by, bx + Math.round(bw * Mth.clamp(progress, 0f, 1f)), by + 2, (a << 24) | 0xFFD978);
        RenderSystem.disableBlend();
    }
}
