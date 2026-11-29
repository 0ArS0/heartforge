package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.porting.balance.tier.BagItem;
import dev.porting.balance.tier.BagNet;
import dev.porting.balance.tier.ModItems;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;

/**
 * Opening a loot bag, gacha style: the bag shakes harder and harder, bursts in its rarity colour (rays, sparks,
 * flash), then the cards come in face down, all backs alike: nothing tells what a card hides. A clicked card lights up
 * grey and trembles; at the end of each beat it either turns over or climbs one colour (green, blue, gold) and trembles
 * again, so until the very last moment nobody knows whether it stops there. Click skips to the end, then closes.
 * Purely cosmetic: the server already put the items in the inventory.
 */
public class GachaScreen extends Screen {
    private static final int[] QCOL = {0xA8A8A8, 0x55E055, 0x4DA6FF, 0xFFB020};
    private static final float INTRO = 1.15f, FLIP = 0.3f;
    /** One beat of suspense: when it ends the card either turns or climbs to the next colour and waits another beat. */
    private static final float STAGE = 0.62f;
    /** Every face-down card wears this until it is clicked. */
    private static final int NEUTRAL = 0x8E88A0;

    private final int rank, bags, color, n;
    private final List<ItemStack> items = new ArrayList<>();
    private final List<Integer> quality = new ArrayList<>();
    private final ItemStack bagStack;
    private final boolean single;
    private final boolean[] played;
    private int shakeSounds = 0;
    private boolean burstPlayed = false;
    private long start = -1;
    private float skip = 0f;
    /** When each card was turned over by the player (seconds on the timeline), -1 = still face down. */
    private float[] revealAt;
    /** When each card was clicked (the suspense started); -1 for cards turned by "reveal all". */
    private float[] chargeAt, nextTick;
    /** The highest colour each charging card was already heard climbing to. */
    private int[] heard;
    /** Notes waiting for their moment: {time, pitch, volume} of a low bass note (the sad two-note fall). */
    private final List<float[]> later = new ArrayList<>();
    // last layout (for clicking on a card)
    private int lx0, ly0, lcols, lcw, lch, lgap;

    public static void open(BagNet.Open p) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || p.items().isEmpty()) return;
        mc.setScreen(new GachaScreen(p));
    }

    private GachaScreen(BagNet.Open p) {
        super(Component.empty());
        this.rank = Mth.clamp(p.rank(), 0, ModItems.BAGS.size() - 1);
        this.bags = p.bags();
        this.bagStack = new ItemStack(ModItems.BAGS.get(rank).get());
        this.color = dev.porting.balance.tier.BagContents.BAGS[rank].color();
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < p.items().size(); i++) order.add(i);
        if (p.bags() > 1) order.sort((a, b) -> Integer.compare(p.quality().get(b), p.quality().get(a)));
        for (int i : order.subList(0, Math.min(order.size(), 32))) {
            items.add(p.items().get(i));
            quality.add(Mth.clamp(p.quality().get(i), 0, 3));
        }
        this.n = items.size();
        this.single = n <= 3;
        this.played = new boolean[n];
        this.revealAt = new float[n];
        java.util.Arrays.fill(revealAt, -1f);
        this.chargeAt = new float[n];
        java.util.Arrays.fill(chargeAt, -1f);
        this.nextTick = new float[n];
        this.heard = new int[n];
    }

    /** The colour a charging card has climbed to so far (never past what it really hides). */
    private int stage(int i, float t) {
        return Mth.clamp((int) ((t - chargeAt[i]) / STAGE), 0, quality.get(i));
    }

    /** How far the current beat has run, 0..1. */
    private float beat(int i, float t) {
        return Mth.clamp((t - chargeAt[i] - stage(i, t) * STAGE) / STAGE, 0f, 1f);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    // ---------- timeline ----------
    private float time() {
        if (start < 0) start = Util.getMillis();
        return (Util.getMillis() - start) / 1000f + skip;
    }

    private float step() {
        return single ? 0.6f : Math.max(0.07f, 1.6f / n);
    }

    private float cardIn(int i) {
        return INTRO + 0.2f + i * (single ? 0.12f : 0.03f);
    }

    private float reveal(int i) {
        return revealAt[i] < 0 ? Float.MAX_VALUE : revealAt[i];
    }

    /** Cards are dealt and waiting to be clicked. */
    private float dealt() {
        return cardIn(n - 1) + 0.3f;
    }

    private boolean allTurned() {
        for (float r : revealAt) if (r < 0) return false;
        return true;
    }

    private float end() {
        if (!allTurned()) return Float.MAX_VALUE;
        float m = 0;
        for (float r : revealAt) m = Math.max(m, r);
        return m + FLIP;
    }

    /** Turns every face-down card, one after the other (skip). */
    private void turnAll(float t) {
        int k = 0;
        for (int i = 0; i < n; i++) {
            if (revealAt[i] < 0) revealAt[i] = t + (k++) * (single ? 0.18f : Math.max(0.03f, 0.6f / n));
        }
    }

    private int cardAt(double mx, double my) {
        if (lcols <= 0) return -1;
        for (int i = 0; i < n; i++) {
            float x = lx0 + (i % lcols) * (lcw + lgap), y = ly0 + (i / lcols) * (lch + lgap);
            if (mx >= x && mx < x + lcw && my >= y && my < y + lch) return i;
        }
        return -1;
    }

    // ---------- sounds ----------
    private static void play(SoundEvent s, float pitch, float vol) {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(s, pitch, vol));
    }

    private void revealSound(int q, float vol) {
        switch (q) {
            case 0 -> {                                   // a poor card: two falling low notes, no sparkle
                play(SoundEvents.NOTE_BLOCK_BASS.value(), 0.7f, 0.9f * vol);
                later.add(new float[] {time() + 0.17f, 0.53f, 0.9f * vol});
            }
            case 1 -> play(SoundEvents.ITEM_PICKUP, 0.9f, 0.6f * vol);   // ordinary: neither good nor bad
            case 2 -> play(SoundEvents.AMETHYST_BLOCK_CHIME, 1.2f, 1.0f * vol);
            default -> {
                play(SoundEvents.PLAYER_LEVELUP, 1.2f, 0.8f * vol);
                play(SoundEvents.FIREWORK_ROCKET_TWINKLE, 1.0f, 0.6f * vol);
            }
        }
    }

    private void sounds(float t) {
        while (shakeSounds < 4 && t >= 0.22f * (shakeSounds + 1)) {
            shakeSounds++;
            play(SoundEvents.BUNDLE_INSERT, 0.7f + 0.12f * shakeSounds, 0.8f);
        }
        if (!burstPlayed && t >= INTRO) {
            burstPlayed = true;
            play(SoundEvents.BUNDLE_DROP_CONTENTS, 0.9f, 1f);
            if (rank >= 1) play(SoundEvents.AMETHYST_BLOCK_RESONATE, 0.8f + 0.1f * rank, 0.8f);
            if (rank >= 3) play(SoundEvents.PLAYER_LEVELUP, 0.8f, 0.6f);
            if (rank >= 4) play(SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, 1f, 0.6f);
        }
        later.removeIf(e -> {
            if (t < e[0]) return false;
            play(SoundEvents.NOTE_BLOCK_BASS.value(), e[1], e[2]);
            return true;
        });
        for (int i = 0; i < n; i++) {
            int qi = quality.get(i);
            if (chargeAt[i] >= 0 && t < revealAt[i] && t >= nextTick[i]) {     // the heartbeat quickens toward the turn
                float p = beat(i, t);
                int st = stage(i, t);
                if (st > heard[i]) {                                               // it did not stop there: one colour up
                    heard[i] = st;
                    play(SoundEvents.NOTE_BLOCK_CHIME.value(), 0.8f + 0.3f * st, 0.9f);
                    play(SoundEvents.AMETHYST_BLOCK_RESONATE, 0.7f + 0.25f * st, 0.5f + 0.15f * st);
                }
                // every colour climbed makes the beat higher and louder
                play(SoundEvents.NOTE_BLOCK_HAT.value(), 0.7f + 0.2f * st + 0.4f * p, 0.3f + 0.1f * st + 0.2f * p);
                if (st == 3 && p > 0.45f) play(SoundEvents.NOTE_BLOCK_BASEDRUM.value(), 0.6f + 0.5f * p, 0.5f * p);
                nextTick[i] = t + Mth.lerp(p, 0.17f, 0.05f);
            }
            if (chargeAt[i] >= 0 && nextTick[i] < Float.MAX_VALUE && t >= revealAt[i]) {   // the climax: the card snaps over
                nextTick[i] = Float.MAX_VALUE;
                play(SoundEvents.BOOK_PAGE_TURN, qi == 0 ? 0.9f : 1.3f, 1f);
                if (qi >= 1) play(SoundEvents.ARMOR_EQUIP_GENERIC.value(), 1.4f, 0.5f);
            }
            if (!played[i] && t >= reveal(i) + FLIP / 2) {
                played[i] = true;
                if (single || quality.get(i) >= 2 || i % 3 == 0) revealSound(quality.get(i), single ? 1f : 0.6f);
            }
        }
    }

    // ---------- input ----------
    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        float t = time();
        if (t < dealt()) {                         // still opening the bag: jump to the dealt cards
            shakeSounds = 4;
            if (!burstPlayed) {
                burstPlayed = true;
                play(SoundEvents.BUNDLE_DROP_CONTENTS, 0.9f, 1f);
            }
            skip += dealt() - t;
            return true;
        }
        if (allTurned()) {
            if (t >= end()) onClose();
            return true;
        }
        if (button == 1) {                         // right click: turn them all
            turnAll(t);
            return true;
        }
        int i = cardAt(mx, my);
        if (i >= 0 && revealAt[i] < 0) {
            chargeAt[i] = t;
            nextTick[i] = t;
            revealAt[i] = t + STAGE * (quality.get(i) + 1);
            play(SoundEvents.BOOK_PAGE_TURN, 0.8f, 0.6f);
        }
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (key == org.lwjgl.glfw.GLFW.GLFW_KEY_SPACE || key == org.lwjgl.glfw.GLFW.GLFW_KEY_ENTER) {
            float t = time();
            if (t < dealt()) skip += dealt() - t;
            if (!allTurned()) turnAll(time());
            else if (time() >= end()) onClose();
            return true;
        }
        if (key == org.lwjgl.glfw.GLFW.GLFW_KEY_ESCAPE && !allTurned()) {   // leaving early still shows what was won
            turnAll(time());
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    // ---------- drawing ----------
    private static int argb(float a, int rgb) {
        return (Mth.clamp((int) (a * 255), 0, 255) << 24) | (rgb & 0xFFFFFF);
    }

    private static float ease(float x) {           // ease-out-back: overshoots a little, then settles
        float c1 = 1.70158f, c3 = c1 + 1;
        return 1 + c3 * (float) Math.pow(x - 1, 3) + c1 * (float) Math.pow(x - 1, 2);
    }

    private static int mix(int a, int b, float k) {
        int r = (int) Mth.lerp(k, (a >> 16) & 255, (b >> 16) & 255);
        int g = (int) Mth.lerp(k, (a >> 8) & 255, (b >> 8) & 255);
        int bl = (int) Mth.lerp(k, a & 255, b & 255);
        return (r << 16) | (g << 8) | bl;
    }

    private void rays(GuiGraphics g, float cx, float cy, int count, int len, int width, float rot, float alpha, int rgb) {
        PoseStack ps = g.pose();
        for (int i = 0; i < count; i++) {
            ps.pushPose();
            ps.translate(cx, cy, 0);
            ps.mulPose(Axis.ZP.rotationDegrees(rot + i * 360f / count));
            g.fillGradient(-width / 2, 0, width - width / 2, len, argb(alpha, rgb), argb(0, rgb));
            ps.popPose();
        }
    }

    @Override
    public void renderBackground(GuiGraphics g, int mx, int my, float pt) {
        // drawn in render()
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        float t = time();
        sounds(t);
        int w = width, h = height;
        float cx = w / 2f, cy = h / 2f;
        g.fill(0, 0, w, h, argb(Math.min(1f, t / 0.3f) * 0.78f, 0x0A0810));
        int len = Math.max(w, h);

        if (t < INTRO) {
            float p = t / INTRO;
            rays(g, cx, cy, 10 + rank * 2, (int) (len * 0.6f * p), 14, t * 25f, 0.10f + 0.25f * p * p, color);
            float amp = 0.5f + p * p * 5f;
            float sx = (float) Math.sin(t * 47) * amp, sy = (float) Math.cos(t * 39) * amp * 0.5f;
            PoseStack ps = g.pose();
            ps.pushPose();
            ps.translate(cx + sx, cy + sy, 0);
            ps.mulPose(Axis.ZP.rotationDegrees((float) Math.sin(t * 30) * p * 14f));
            float s = 4f + p * 1.8f;
            ps.scale(s, s, 1);
            g.renderItem(bagStack, -8, -8);
            ps.popPose();
            return;
        }

        float bt = t - INTRO;
        // rays behind everything, stronger for the rarer bags
        rays(g, cx, cy, 12 + rank * 2, len, 12 + rank * 2, t * 12f, Math.min(1f, bt * 3) * (0.05f + 0.035f * rank), color);
        // sparks flying out of the bag
        if (bt < 1.2f) {
            for (int i = 0; i < 36; i++) {
                float fr = ((i * 7919) % 100) / 100f;
                double a = i * Math.PI * 2 / 36 + fr;
                float d = bt * (140 + 160 * fr) * (1.2f - bt * 0.4f);
                int px = (int) (cx + Math.cos(a) * d), py = (int) (cy + Math.sin(a) * d);
                int sz = 1 + (i % 3);
                g.fill(px, py, px + sz, py + sz, argb(1f - bt / 1.2f, i % 4 == 0 ? 0xFFFFFF : color));
            }
        }

        // cards
        int cw = single ? 62 : 34, ch = single ? 86 : 46, gap = single ? 20 : 6;
        int cols = single ? n : Math.min(n, Math.max(4, Math.min(8, (w - 40) / (cw + gap)))), rows = (n + cols - 1) / cols;
        int totalW = cols * cw + (cols - 1) * gap, totalH = rows * ch + (rows - 1) * gap;
        int x0 = (int) (cx - totalW / 2f), y0 = (int) (cy - totalH / 2f) - (single ? 6 : 0);
        lx0 = x0; ly0 = y0; lcols = cols; lcw = cw; lch = ch; lgap = gap;

        // title
        float ta = Math.min(1f, bt * 3);
        Component title = bags > 1 ? Component.translatable("comamigos_balance.bag.many", bags).withStyle(BagItem.style(rank))
                : bagStack.getHoverName();
        PoseStack ps = g.pose();
        ps.pushPose();
        ps.translate(cx, y0 - 30, 300);
        ps.scale(2f, 2f, 1);
        g.drawCenteredString(font, title, 0, 0, argb(ta, 0xFFFFFF));
        ps.popPose();

        ItemStack hovered = null;
        for (int i = 0; i < n; i++) {
            float a = Mth.clamp((t - cardIn(i)) / 0.3f, 0f, 1f);
            if (a <= 0) continue;
            int col = i % cols, row = i / cols;
            float x = x0 + col * (cw + gap) + cw / 2f;
            float y = y0 + row * (ch + gap) + ch / 2f + (1 - ease(a)) * 40;
            float f = Mth.clamp((t - reveal(i)) / FLIP, 0f, 1f);
            boolean front = f >= 0.5f;
            int q = quality.get(i);
            float since = t - reveal(i) - FLIP;
            if (front && q >= 2) {   // jackpot / rare: its own rays behind the card
                rays(g, x, y, q == 3 ? 14 : 8, (int) (ch * (q == 3 ? 1.6f : 1.1f)), q == 3 ? 6 : 4, t * 40f,
                        Math.min(1f, since * 4 + 0.3f) * (q == 3 ? 0.55f : 0.3f), QCOL[q]);
            }
            float sx = Math.max(0.03f, Math.abs((float) Math.cos(Math.PI * f)));
            // suspense: from the click to the turn the card trembles harder and harder, swells and glows
            boolean charging = chargeAt[i] >= 0 && t < revealAt[i];
            int st = charging ? stage(i, t) : q;
            float charge = charging ? Math.max(0.02f, beat(i, t)) : 0f;
            float drama = 0.5f + 0.25f * st;                                    // every colour climbed shakes it harder
            float swell = 1f + 0.14f * drama * charge * charge;
            int back = chargeAt[i] >= 0 ? QCOL[st] : NEUTRAL;                   // untouched cards all look alike
            // the instant it climbs a colour: a white flash that fades
            float climb = charging && st > 0 ? Mth.clamp(1f - beat(i, t) / 0.22f, 0f, 1f) : 0f;
            if (charge > 0) {
                x += (float) Math.sin(t * 61f + i) * charge * charge * 3.2f * drama;
                y += (float) Math.cos(t * 47f + i * 2) * charge * charge * 2.2f * drama;
                if (st >= 1) rays(g, x, y, 6 + st * 3, (int) (ch * (0.6f + (0.3f + 0.2f * st) * charge)), 3, t * 90f,
                        charge * charge * 0.45f, mix(back, 0xFFFFFF, 0.5f));
            }
            ps.pushPose();
            ps.translate(x, y, 0);
            boolean hover = !front && revealAt[i] < 0 && t >= dealt()
                    && mx >= x - cw / 2f && mx < x + cw / 2f && my >= y - ch / 2f && my < y + ch / 2f;
            float lift = hover ? 1.06f : 1f;                                   // a face-down card under the mouse rises a little
            ps.scale(sx * lift * swell * (front && since < 0.15f && since > 0 ? 1.08f : 1f), lift * swell, 1);
            int hw = cw / 2, hh = ch / 2;
            if (!front) {
                g.fill(-hw - 1, -hh - 1, hw + 1, hh + 1, argb(a, 0x000000));
                float shim = climb * 0.8f;
                g.fill(-hw, -hh, hw, hh, argb(a, mix(back, 0xFFFFFF, shim)));
                g.fillGradient(-hw + 2, -hh + 2, hw - 2, hh - 2, argb(a, mix(back, 0x14101A, 0.62f - shim * 0.25f)),
                        argb(a, mix(back, 0x08060C, 0.86f)));
                ps.pushPose();
                ps.translate(0, 0, 10);
                ps.scale(single ? 3f : 2f, single ? 3f : 2f, 1);
                g.drawCenteredString(font, "?", 0, -4, argb(a, charge > 0 ? mix(back, 0xFFFFFF, charge) : back));
                ps.popPose();
                if (charge > 0) {                                                 // the glow building under the back of the card
                    int glow = argb(charge * charge * 0.75f * Math.min(1f, drama + 0.2f), mix(back, 0xFFFFFF, 0.6f));
                    g.fill(-hw - 2, -hh - 2, hw + 2, -hh, glow);
                    g.fill(-hw - 2, hh, hw + 2, hh + 2, glow);
                    g.fill(-hw - 2, -hh, -hw, hh, glow);
                    g.fill(hw, -hh, hw + 2, hh, glow);
                    g.fill(-hw, -hh, hw, hh, argb(Math.max(charge * charge * charge * 0.4f * drama, climb * 0.6f), 0xFFFFFF));
                }
            } else {
                float pulse = q == 3 ? 0.5f + 0.5f * (float) Math.sin(t * 8) : 0f;
                int border = mix(QCOL[q], 0xFFFFFF, pulse * 0.5f);
                g.fill(-hw - 1, -hh - 1, hw + 1, hh + 1, 0xFF000000);
                g.fill(-hw, -hh, hw, hh, 0xFF000000 | border);
                g.fillGradient(-hw + 2, -hh + 2, hw - 2, hh - 2, 0xFF000000 | mix(QCOL[q], 0x101018, 0.55f),
                        0xFF000000 | mix(QCOL[q], 0x05050A, 0.85f));
                ps.pushPose();
                ps.translate(0, single ? -4 : -2, 0);
                float is = single ? 2.6f : 1.5f;
                ps.scale(is, is, 1);
                g.renderItem(items.get(i), -8, -8);
                ps.popPose();
                if (chargeAt[i] >= 0 && since < 0.22f) {                          // the flash of the reveal, fading out
                    ps.pushPose();
                    ps.translate(0, 0, 250);
                    g.fill(-hw, -hh, hw, hh, argb(Mth.clamp(1f - Math.max(0f, since) / 0.22f, 0f, 1f) * (0.25f + 0.2f * q), 0xFFFFFF));
                    ps.popPose();
                }
                if (items.get(i).getCount() > 1) {
                    ps.pushPose();
                    ps.translate(0, 0, 300);
                    String c = "x" + items.get(i).getCount();
                    g.drawString(font, c, hw - 3 - font.width(c), hh - 11, 0xFFFFFF, true);
                    ps.popPose();
                }
            }
            ps.popPose();
            if (front) {
                if (single) {
                    List<FormattedCharSequence> lines = font.split(items.get(i).getHoverName(), cw + 34);
                    for (int k = 0; k < Math.min(2, lines.size()); k++) {
                        ps.pushPose();
                        ps.translate(0, 0, 300);
                        g.drawCenteredString(font, lines.get(k), (int) x, (int) (y + ch / 2f + 6 + k * 10), 0xFF000000 | mix(QCOL[q], 0xFFFFFF, 0.35f));
                        ps.popPose();
                    }
                } else if (mx >= x - cw / 2f && mx < x + cw / 2f && my >= y - ch / 2f && my < y + ch / 2f) {
                    hovered = items.get(i);
                }
            }
        }

        boolean done = t >= end();
        Component hint = done ? Component.translatable("comamigos_balance.bag.close")
                : Component.translatableWithFallback("comamigos_balance.bag.pick", "Clique nas cartas para revelar  ·  Espaço revela todas");
        float blink = done ? 0.55f + 0.45f * (float) Math.sin(t * 4) : 0.45f;
        ps.pushPose();
        ps.translate(0, 0, 300);
        g.drawCenteredString(font, hint, (int) cx, y0 + totalH + (single ? 36 : 14), argb(blink, 0xDDDDDD));
        ps.popPose();
        if (hovered != null) g.renderTooltip(font, hovered, mx, my);
    }
}
