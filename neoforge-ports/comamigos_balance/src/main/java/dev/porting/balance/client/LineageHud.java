package dev.porting.balance.client;

import dev.porting.balance.ComamigosBalance;
import dev.porting.balance.tier.LineageNet;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.List;
import java.util.Objects;
import net.minecraft.Util;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RenderGuiEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;

/**
 * The lineage outside its screen: the one memory the player chose to follow, small at the left edge; a short notice at the
 * top when a memory is lived, settles, or the next form calls (never in the chat); and LineageScreen in place of the
 * origin screen of NeoOrigins for the five lineages.
 */
public final class LineageHud {
    private LineageHud() {}

    private record Notice(String above, String text, int colour, long from) {}

    private static final long SHOWN = 4600;
    private static final ArrayDeque<String[]> WAITING = new ArrayDeque<>();
    private static final int[] TONES = {0xE9E2D6, LineageScreen.GOLD, LineageScreen.GOOD};
    private static Notice notice;
    private static CompoundTag seen;
    private static String follow;
    private static float bar;
    private static boolean plain;                                                          // the next origin screen is the real one

    public static void register(IEventBus modBus, IEventBus bus) {
        modBus.addListener(RegisterGuiLayersEvent.class, e -> e.registerAbove(VanillaGuiLayers.BOSS_OVERLAY,
                ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "lineage"), LineageHud::draw));
        bus.addListener(ClientPlayerNetworkEvent.LoggingOut.class, e -> {
            LineageNet.client = new CompoundTag();
            seen = null;
            notice = null;
            WAITING.clear();
        });
        bus.addListener(RenderGuiEvent.Pre.class, e -> {
            if (covers()) e.setCanceled(true);
        });
        if (ModList.get().isLoaded("neoorigins")) bus.addListener(ScreenEvent.Opening.class, e -> {
            e.setNewScreen(OriginChoiceScreen.instead(e.getNewScreen()));
            if (!Origins.is(e.getNewScreen())) return;
            if (HeartSign.peeking()) { e.setCanceled(true); return; }                          // the same letter, with Alt
            if (!plain && LineageScreen.ownRace() >= 0) e.setNewScreen(new LineageScreen(new String[0]));
            plain = false;
        });
    }

    /** These screens hide everything behind it: neither world nor hud are drawn meanwhile (LineageCoverMixin). */
    public static boolean covers() { return Minecraft.getInstance().screen instanceof LoreScreen; }

    /** Only touched with NeoOrigins installed. */
    private static final class Origins {
        static boolean is(Object screen) { return screen instanceof com.cyberday1.neoorigins.screen.OriginInfoScreen; }

        static net.minecraft.client.gui.screens.Screen make() { return new com.cyberday1.neoorigins.screen.OriginInfoScreen(); }
    }

    /** The screen with race, class and past, as NeoOrigins draws it. */
    static void origins() {
        plain = true;
        Minecraft.getInstance().setScreen(Origins.make());
    }

    // ---- the memory being followed, kept between sessions
    private static Path file() { return FMLPaths.CONFIGDIR.get().resolve("heartforge").resolve("lembranca.txt"); }

    static String followed() {
        if (follow == null) {
            follow = "";
            try {
                if (Files.exists(file())) follow = Files.readString(file()).trim();
            } catch (Exception ignored) {
            }
        }
        return follow;
    }

    static void follow(String id) {
        follow = id.equals(followed()) ? "" : id;
        bar = 0;
        try {
            Files.createDirectories(file().getParent());
            Files.writeString(file(), follow);
        } catch (Exception ignored) {
        }
    }

    private static LineageScreen.Ask ask(int race, String id) {
        if (race < 0 || !id.matches("[1-9]\\.\\d{1,2}") || id.charAt(0) - '0' > LineageScreen.reach(race)) return null;
        List<LineageScreen.Ask> asks = LineageScreen.book().get(race).stages().get(id.charAt(0) - '0').asks();
        int i = Integer.parseInt(id.substring(2));
        return i < asks.size() ? asks.get(i) : null;
    }

    // ---- notices
    /** Compares the server's last word with the one before: what was lived, what settled, what calls. */
    private static void listen() {
        CompoundTag now = LineageNet.client, was = seen;
        if (now == was) return;
        seen = now;
        if (was == null || was.isEmpty() || !was.getString("race").equals(now.getString("race")) || was.getInt("tier") != now.getInt("tier")) return;
        int race = LineageScreen.ownRace();
        CompoundTag m = now.getCompound("m"), old = was.getCompound("m");
        for (String id : m.getAllKeys()) {
            LineageScreen.Ask a = ask(race, id);
            if (a == null || a.target() == 0) continue;
            int s = m.getCompound(id).getInt("s"), n = m.getCompound(id).getInt("n"), s0 = old.getCompound(id).getInt("s"), n0 = old.getCompound(id).getInt("n");
            if (s != s0) WAITING.add(s == 1 ? new String[]{"Lembrança vivida", a.text(), "1"} : new String[]{"Lembrança assentada", a.text(), "2"});
            else if (n > n0 && !a.whole() && a.target() <= 10 && !id.equals(followed())) WAITING.add(new String[]{n + " de " + a.target() + " " + a.unit(), a.text(), "0"});
        }
        if (now.getBoolean("ready") && !was.getBoolean("ready"))
            WAITING.add(new String[]{"A linhagem chama", "O corpo está pronto para despertar como " + LineageScreen.book().get(race).stages().get(now.getInt("tier") + 1).name() + ".", "1"});
    }

    private static void draw(GuiGraphics g, DeltaTracker delta) {
        listen();
        Minecraft mc = Minecraft.getInstance();
        if (mc.options.hideGui || mc.player == null || covers()) return;
        following(g, mc.font);
        long t = Util.getMillis();
        if (notice != null && t - notice.from > SHOWN) notice = null;
        if (notice == null && !WAITING.isEmpty() && mc.screen == null) {                   // behind an open screen nobody would read it
            String[] w = Objects.requireNonNull(WAITING.poll());
            notice = new Notice(w[0], w[1], TONES[Integer.parseInt(w[2])], t);
            mc.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.AMETHYST_BLOCK_CHIME, w[2].equals("0") ? 1.4f : 0.8f, 0.6f));
        }
        if (notice == null) return;
        float age = t - notice.from, in = Mth.clamp(age / 260f, 0f, 1f), out = Mth.clamp((SHOWN - age) / 400f, 0f, 1f), k = Math.min(1 - (1 - in) * (1 - in), out);
        if (k < 0.03f) return;
        List<FormattedCharSequence> lines = mc.font.split(Component.literal(notice.text), 190);
        int w = mc.font.width(notice.above);
        for (FormattedCharSequence l : lines) w = Math.max(w, mc.font.width(l));
        w = w / 2 + 14;
        int cx = g.guiWidth() / 2, y = 44 - (int) ((1 - k) * 14), h = 19 + lines.size() * 10;
        int fade = (int) (k * 255) << 24;
        for (int x = 0; x < w + 30; x += 2) {                                              // a band that dissolves to the sides
            int a = (int) (k * 190 * Math.min(1f, (w + 30 - x) / 40f)) << 24;
            g.fill(cx + x, y, cx + x + 2, y + h, a | 0x0A080D);
            g.fill(cx - x - 2, y, cx - x, y + h, a | 0x0A080D);
        }
        int half = (int) (w * in);
        g.fill(cx - half, y, cx + half, y + 1, fade | notice.colour);
        g.drawCenteredString(mc.font, notice.above, cx, y + 5, fade | notice.colour);
        int ty = y + 16;
        for (FormattedCharSequence l : lines) { g.drawCenteredString(mc.font, l, cx, ty, fade | 0xE9E2D6); ty += 10; }
    }

    private static void following(GuiGraphics g, Font font) {
        CompoundTag now = LineageNet.client;
        String id = followed();
        if (id.isEmpty() || now.isEmpty() || Minecraft.getInstance().getDebugOverlay().showDebugScreen()) return;
        int race = LineageScreen.ownRace();
        LineageScreen.Ask a = ask(race, id);
        CompoundTag m = now.getCompound("m").getCompound(id);
        if (a == null || a.target() == 0 || id.charAt(0) - '0' > now.getInt("tier") + 1 || m.getInt("s") != 0 || !now.getBoolean("on") && race != 4) return;
        int c = List.of(LineageScreen.CATEGORIES).indexOf(a.nature()), tone = c < 0 ? LineageScreen.book().get(race).colour() : LineageScreen.CATEGORY_COLOURS[c];
        List<FormattedCharSequence> lines = font.split(Component.literal(a.text()), 140);
        int n = Math.min(a.target(), m.getInt("n")), w = 118, x = 6, y = (int) (g.guiHeight() * 0.36f), h = 16 + (lines.size() * 10 + 10) * 3 / 4;
        bar += (n / (float) a.target() - bar) * 0.1f;
        g.fill(x, y, x + w, y + h, 0x70080609);
        g.fill(x, y, x + 1, y + h, 0xFF000000 | tone);
        g.pose().pushPose();
        g.pose().translate(x + 6, y + 4, 0);
        g.pose().scale(0.75f, 0.75f, 1f);
        int ty = 0;
        for (FormattedCharSequence l : lines) { g.drawString(font, l, 0, ty, 0xFFE9E2D6, true); ty += 10; }
        g.drawString(font, n + " de " + a.target() + " " + a.unit(), 0, ty + 2, 0xFF000000 | tone, true);
        g.pose().popPose();
        g.fill(x + 6, y + h - 5, x + w - 6, y + h - 3, 0x50FFFFFF);
        g.fill(x + 6, y + h - 5, x + 6 + Math.round((w - 12) * bar), y + h - 3, 0xFF000000 | tone);
    }
}
