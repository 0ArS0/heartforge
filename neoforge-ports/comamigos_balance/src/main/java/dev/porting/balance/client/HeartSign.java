package dev.porting.balance.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.porting.balance.ComamigosBalance;
import dev.porting.balance.tier.TakenHearts;
import dev.porting.balance.tier.TakenKinds;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.Util;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.ChatScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.client.settings.KeyConflictContext;
import net.neoforged.neoforge.client.settings.KeyModifier;
import org.lwjgl.glfw.GLFW;

/**
 * Coração Caído: what beats in the chest, small on the hud. Holding the key (Alt+O) opens beside it what each heart gives and takes; with the
 * chat open the pointer does the same, and a click opens the page of the hearts (LineageScreen). It also opens by itself for a moment when a
 * heart is taken. Moved with the bars of the lineage (key H).
 */
public final class HeartSign {
    private HeartSign() {}

    private static final int SLOT = 18, ROOM = 2, CARD = 196;
    private static final long TELLS = 9000;                    // ms it stays open after a heart is taken
    private static final KeyMapping KEY = new KeyMapping("comamigos_balance.taken.feel", KeyConflictContext.IN_GAME, KeyModifier.ALT, InputConstants.Type.KEYSYM,
            GLFW.GLFW_KEY_O, "key.categories.comamigos_balance");
    private static long taken = -TELLS;
    private static float open;                                 // 0 closed, 1 open

    private static final MovableHud PLACE = new MovableHud("coracoes.txt", SLOT * ROOM, SLOT) {
        @Override int homeX(int width) { return 6; }

        @Override int homeY(int height) { return height * 2 / 5; }

        @Override boolean wanted() { return TakenHearts.slots(TakenClient.me()) > 0; }

        @Override void sample(GuiGraphics g, int x, int y) {
            List<String> held = TakenHearts.held(TakenClient.me());
            icons(g, held.isEmpty() ? List.of("gaia") : held, x, y, g.guiWidth());
        }

        @Override Component name() { return Component.translatable("comamigos_balance.taken.sign"); }
    };

    public static void register(IEventBus modBus, IEventBus bus) {
        modBus.addListener(RegisterKeyMappingsEvent.class, e -> e.register(KEY));
        modBus.addListener(RegisterGuiLayersEvent.class, e -> e.registerAbove(VanillaGuiLayers.EFFECTS,
                ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "heart_sign"), (g, delta) -> {
                    Minecraft mc = Minecraft.getInstance();
                    List<String> held = TakenHearts.held(mc.player);
                    if (held.isEmpty() || PLACE.editing(mc.screen)) {
                        open = 0;
                        return;
                    }
                    int x = PLACE.x(g.guiWidth()), y = PLACE.y(g.guiHeight());
                    icons(g, held, x, y, g.guiWidth());
                    boolean chat = mc.screen instanceof ChatScreen;
                    if (chat) {                                 // the pointer is drawn above, with the chat itself
                        open = 0;
                        return;
                    }
                    boolean asked = peeking() || Util.getMillis() - taken < TELLS;
                    open = Mth.clamp(open + (asked ? 0.12f : -0.16f) * Math.min(3f, mc.getTimer().getRealtimeDeltaTicks() * 3f), 0f, 1f);
                    if (open > 0.02f) card(g, held, x, y, open);
                }));
        PLACE.listen(bus);
        bus.addListener(ScreenEvent.Render.Post.class, e -> {
            if (!hovered(e.getScreen(), e.getMouseX(), e.getMouseY())) return;
            GuiGraphics g = e.getGuiGraphics();
            g.pose().pushPose();
            g.pose().translate(0, 0, 300);
            card(g, TakenHearts.held(TakenClient.me()), PLACE.x(g.guiWidth()), PLACE.y(g.guiHeight()), 1f);
            g.pose().popPose();
        });
        bus.addListener(ScreenEvent.MouseButtonPressed.Pre.class, e -> {
            if (e.getButton() != 0 || !(e.getScreen() instanceof ChatScreen) || !hovered(e.getScreen(), e.getMouseX(), e.getMouseY())) return;
            e.setCanceled(true);
            Minecraft.getInstance().setScreen(new LineageScreen(new String[0]));
        });
    }

    /** The key is held: with the same letter as the screen of the lineage, that one must not open. */
    static boolean peeking() { return Minecraft.getInstance().screen == null && KEY.isDown(); }

    /** He has just taken one. */
    static void tell() { taken = Util.getMillis(); }

    private static boolean hovered(net.minecraft.client.gui.screens.Screen s, double mx, double my) {
        return (s instanceof ChatScreen && !Minecraft.getInstance().options.hideGui || PLACE.editing(s)) && !TakenHearts.held(TakenClient.me()).isEmpty() && PLACE.over(s, mx, my);
    }

    /** One small heart beside the other, beating; on the right half of the screen they lean to the right. */
    private static void icons(GuiGraphics g, List<String> hearts, int x, int y, int width) {
        boolean right = x + PLACE.wide / 2 > width / 2;
        for (int i = 0; i < hearts.size(); i++) {
            float beat = Math.max(0f, Mth.sin(Util.getMillis() / 230f - i * 0.9f)), size = 1f + 0.14f * beat * beat;
            int at = right ? x + PLACE.wide - SLOT * (hearts.size() - i) : x + SLOT * i;
            g.pose().pushPose();
            g.pose().translate(at + SLOT / 2f, y + SLOT / 2f, 0);
            g.pose().scale(size, size, 1f);
            g.renderItem(new ItemStack(LineageScreen.item(hearts.get(i))), -8, -8);
            g.pose().popPose();
        }
    }

    private record Line(FormattedCharSequence text, int tone, int gap) {}

    /** What they give and take, beside the icons, on the side where there is room. */
    private static void card(GuiGraphics g, List<String> hearts, int x, int y, float open) {
        var font = Minecraft.getInstance().font;
        int w = Math.min(CARD, g.guiWidth() - PLACE.wide - 16), high = 10;
        List<Line> lines = new ArrayList<>();
        for (String h : hearts) {
            int tone = LineageScreen.NATURE_COLOURS[TakenKinds.ALL.get(h).nature().ordinal()];
            add(lines, LineageScreen.item(h).getDescription(), LoreScreen.mix(tone, 0xFFFFFF, 0.35f), lines.isEmpty() ? 0 : 5, w);
            add(lines, Component.translatable("comamigos_balance.taken." + h + ".gift"), LoreScreen.mix(LoreScreen.GOOD, 0xFFFFFF, 0.35f), 1, w);
            add(lines, Component.translatable("comamigos_balance.taken." + h + ".curse"), LoreScreen.mix(LoreScreen.BAD, 0xFFFFFF, 0.35f), 1, w);
        }
        for (String c : TakenHearts.chords(hearts)) {
            add(lines, Component.translatable("comamigos_balance.taken.chord", Component.translatable("comamigos_balance.taken.chord." + c)), LoreScreen.GOLD, 5, w);
            add(lines, Component.translatable("comamigos_balance.taken.chord." + c + ".does"), 0xE9E2D6, 1, w);
        }
        for (Line l : lines) high += 10 + l.gap;
        boolean right = x + PLACE.wide / 2 > g.guiWidth() / 2;
        int left = right ? x - w - 5 : x + Math.max(SLOT * hearts.size(), SLOT) + 5, top = Mth.clamp(y + SLOT / 2 - high / 2, 4, Math.max(4, g.guiHeight() - high - 4));
        int ink = Math.max(5, (int) (open * 255)) << 24;
        left += (int) ((1 - open) * (right ? 8 : -8));
        g.fill(left, top, left + w, top + high, (int) (open * 0xD8) << 24 | 0x0B0910);
        g.fill(right ? left + w - 2 : left, top, right ? left + w : left + 2, top + high, ink | 0x8A64FF);
        int ty = top + 5;
        for (Line l : lines) {
            ty += l.gap;
            g.drawString(font, l.text, left + 8, ty, ink | l.tone, false);
            ty += 10;
        }
    }

    private static void add(List<Line> to, Component text, int tone, int gap, int w) {
        for (FormattedCharSequence l : Minecraft.getInstance().font.split(text, w - 16)) {
            to.add(new Line(l, tone & 0xFFFFFF, gap));
            gap = 0;
        }
    }
}
