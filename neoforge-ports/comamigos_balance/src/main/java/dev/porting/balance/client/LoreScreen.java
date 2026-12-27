package dev.porting.balance.client;

import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.pipeline.TextureTarget;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix4f;

/**
 * What LineageScreen and OriginChoiceScreen share: the dark page lit by the colour of a lineage, the body on its light,
 * painted aside so that it does not weigh on the frame rate, and the small drawing pieces. These screens cover the whole
 * window, so the world and the hud are not drawn behind them (LineageHud.covers).
 */
abstract class LoreScreen extends Screen {
    record Hit(int x, int y, int w, int h, Runnable act) {
        boolean in(double mx, double my) { return mx >= x && mx < x + w && my >= y && my < y + h; }
    }

    static final int TOP = 24;
    static final int TEXT = 0xFFE9E2D6, SOFT = 0xFFA79F94, FAINT = 0xFF6B655E, GOOD = 0x86C96A, BAD = 0xDC5F4E, GOLD = 0xF0C45A;

    final List<Hit> hits = new ArrayList<>();
    final long opened = Util.getMillis();
    int mx, my;
    float yaw = 25f;
    boolean turning, touched;
    private RenderTarget canvas;                                                       // the body, painted some 30 times a second
    private Object painted;
    private long paintedAt;

    LoreScreen(Component title) { super(title); }

    @Override
    public boolean isPauseScreen() { return false; }

    /** The next frame paints the body again. */
    final void repaint() { painted = null; }

    /** Until someone turns it by hand, the body sways slowly. */
    final void idle() { if (!touched) yaw = 25f + 18f * Mth.sin((Util.getMillis() - opened) / 2600f); }

    static int mix(int a, int b, float k) {
        int r = (int) Mth.lerp(k, a >> 16 & 255, b >> 16 & 255), g = (int) Mth.lerp(k, a >> 8 & 255, b >> 8 & 255), l = (int) Mth.lerp(k, a & 255, b & 255);
        return r << 16 | g << 8 | l;
    }

    static int alpha(int rgb, float a) { return (int) (Mth.clamp(a, 0f, 1f) * 255) << 24 | rgb & 0xFFFFFF; }

    /** The page, with light behind the body (between left and right) and motes of the lineage. */
    final void backdrop(GuiGraphics g, int c, int left, int right, int foot) {
        int deep = mix(0x07060A, c, 0.07f);
        g.fillGradient(0, 0, width, height, 0xFF000000 | mix(0x050407, c, 0.02f), 0xFF000000 | deep);
        int half = (right - left) / 2, cx = left + half;
        for (int x = -half; x < half; x += 2) {
            float k = 1f - Math.abs(x) / (float) half;
            g.fillGradient(cx + x, TOP, cx + x + 2, foot, alpha(c, 0.02f * k), alpha(c, 0.30f * k * k));
        }
        float t = (Util.getMillis() - opened) / 1000f;                                 // embers, leaves, moonlight
        for (int i = 0; i < 46; i++) {
            float seed = i * 0.6180339f % 1f, speed = 5f + 9f * (i * 0.371f % 1f), room = foot - TOP;
            float up = (t * speed + seed * room * 3f) % room, x = width * (i * 0.7548776f % 1f) + Mth.sin(t * 0.6f + i) * 7f;
            float glow = Mth.sin(up / room * Mth.PI) * (x >= left && x < right ? 0.55f : 0.16f);
            int size = i % 5 == 0 ? 2 : 1, y = (int) (foot - up);
            g.fill((int) x, y, (int) x + size, y + size, alpha(mix(c, 0xFFFFFF, 0.35f), glow));
        }
    }

    /** Where the body stands. */
    static void pedestal(GuiGraphics g, int cx, int floor, int wide, int c) {
        for (int i = -7; i <= 7; i++) {
            int half = (int) (wide * 0.33f * Math.sqrt(1 - i * i / 56.0));
            g.fill(cx - half, floor + i, cx + half, floor + i + 1, alpha(mix(c, 0x000000, 0.5f), 0.30f - Math.abs(i) * 0.02f));
        }
    }

    /** The page comes out of the dark when it opens. */
    final void curtain(GuiGraphics g) {
        float in = (Util.getMillis() - opened) / 220f;
        if (in >= 1f) return;
        g.pose().pushPose();
        g.pose().translate(0, 0, 500);
        g.fill(0, 0, width, height, alpha(0, 1f - in));
        g.pose().popPose();
    }

    final void words(GuiGraphics g, String s, float x, float y, float size, int colour, boolean centred) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(size, size, 1f);
        g.drawString(font, s, centred ? -font.width(s) / 2 : 0, 0, colour, true);
        g.pose().popPose();
    }

    final void diamond(GuiGraphics g, int cx, int cy, int r, int colour) {
        for (int i = -r; i <= r; i++) {
            int w = r - Math.abs(i);
            g.fill(cx - w, cy + i, cx + w + 1, cy + i + 1, colour);
        }
    }

    final void frame(GuiGraphics g, int x, int y, int w, int h, int fill, int edge) {
        g.fill(x, y, x + w, y + h, fill);
        g.fill(x + 2, y, x + w - 2, y + 1, edge);
        g.fill(x + 2, y + h - 1, x + w - 2, y + h, edge);
        g.fill(x, y + 2, x + 1, y + h - 2, edge);
        g.fill(x + w - 1, y + 2, x + w, y + h - 2, edge);
    }

    final int wrap(GuiGraphics g, String text, int x, int y, int w, int colour) {
        for (FormattedCharSequence l : font.split(Component.literal(text), w)) {
            g.drawString(font, l, x, y, colour, false);
            y += 10;
        }
        return y;
    }

    /** Powers under the heading of their kind, each with its icon and gesture. */
    final int gifts(GuiGraphics g, List<LineageGifts.Gift> gifts, int x, int y, int w) {
        String last = "";
        for (LineageGifts.Gift d : gifts) {
            int tone = 0xFF000000 | d.colour();
            if (!d.kind().equals(last)) {
                if (!last.isEmpty()) y += 4;
                g.drawString(font, d.kind(), x, y, tone, false);
                g.fill(x + font.width(d.kind()) + 5, y + 4, x + w, y + 5, alpha(d.colour(), 0.3f));
                y += 13;
                last = d.kind();
            }
            int start = y;
            boolean seen = y > TOP - 40 && y < height;
            if (seen) g.renderItem(new ItemStack(d.icon()), x, y - 1);
            g.drawString(font, d.name(), x + 21, y, TEXT, false);
            if (!d.key().isEmpty()) g.drawString(font, d.key(), x + w - font.width(d.key()), y, tone, false);
            y = wrap(g, d.text(), x + 21, y + 11, w - 21, SOFT);
            y = Math.max(y, start + 18) + 5;
        }
        return y;
    }

    /** Tens of thousands of faces: painted aside about 30 times a second (60 while turned by hand), and that picture shown in every frame. */
    final void paint(GuiGraphics g, int left, int right, int foot, Object what, Runnable body) {
        if (Minecraft.useShaderTransparency()) {                                       // "fabulous" graphics paint on targets of their own
            body.run();
            return;
        }
        RenderTarget main = minecraft.getMainRenderTarget();
        long now = Util.getMillis();
        boolean fresh = canvas == null || canvas.width != main.width || canvas.height != main.height;
        g.flush();
        if (fresh) {
            if (canvas == null) canvas = new TextureTarget(main.width, main.height, true, Minecraft.ON_OSX);
            else canvas.resize(main.width, main.height, Minecraft.ON_OSX);
        }
        if (fresh || painted != what || now - paintedAt >= (turning ? 16 : 33)) {
            painted = what;
            paintedAt = now;
            RenderSystem.disableScissor();                                             // it would hold the clearing back too
            canvas.setClearColor(0f, 0f, 0f, 0f);
            canvas.clear(Minecraft.ON_OSX);
            canvas.bindWrite(true);
            try {
                body.run();
                g.flush();
            } finally {
                main.bindWrite(true);
            }
        }
        float u0 = left / (float) width, u1 = right / (float) width, top = 1f - TOP / (float) height, bottom = 1f - foot / (float) height;
        Matrix4f at = g.pose().last().pose();
        RenderSystem.setShader(GameRenderer::getPositionTexShader);
        RenderSystem.setShaderTexture(0, canvas.getColorTextureId());
        RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
        RenderSystem.disableDepthTest();
        RenderSystem.enableBlend();                                                    // what was painted already carries its own alpha
        RenderSystem.blendFunc(GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA);
        BufferBuilder b = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
        b.addVertex(at, left, foot, 0).setUv(u0, bottom);
        b.addVertex(at, right, foot, 0).setUv(u1, bottom);
        b.addVertex(at, right, TOP, 0).setUv(u1, top);
        b.addVertex(at, left, TOP, 0).setUv(u0, top);
        BufferUploader.drawWithShader(b.buildOrThrow());
        RenderSystem.defaultBlendFunc();
        RenderSystem.enableDepthTest();
    }

    @Override
    public void removed() {
        if (canvas != null) canvas.destroyBuffers();
        canvas = null;
    }
}
