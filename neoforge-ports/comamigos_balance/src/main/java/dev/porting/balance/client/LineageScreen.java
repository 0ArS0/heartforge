package dev.porting.balance.client;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.systems.RenderSystem;
import dev.porting.balance.tier.LineageNet;
import dev.porting.balance.tier.TakenHearts;
import dev.porting.balance.tier.TierSync;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.Util;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

/**
 * The lineage, on a screen of our own: the body in each form (alive, turned with the mouse), the path from birth to the
 * incarnation and, for each form, five pages: the memories it asks for with how far each one went, what it gives, what it
 * weighs, the powers of the race and how one evolves at all. Words come from linhagens.py and lembrancas.py
 * (heartforge_gallery/linhagens.json); how far this character went comes from the server (LineageNet). It opens in place
 * of the origin screen of NeoOrigins for the five lineages (LineageHud). "/linhagem tela exemplo" shows made-up progress.
 */
final class LineageScreen extends LoreScreen {
    /** target 0 = a memory nobody counts yet. */
    record Ask(String nature, String text, int target, String unit, boolean whole, String how) {}

    record Stage(String name, String era, String theme, List<Ask> asks, List<String> gives, List<String> kept, List<String> weighs, List<String> carried,
                 String lifted, int need, int kinds, int old, int dawns, String[] rite, String today) {}

    record Race(String key, String name, int colour, String home, List<String[]> how, List<Stage> stages) {}

    static final int BOTTOM = 46, LAST = 10, APEX = 3;

    private static final int MEMORIES = 0, GIFTS = 1, BURDENS = 2, POWERS = 3, PATH = 4, HEARTS = 5;
    private static final String[] TABS = {"Lembranças", "Dons", "Fardos", "Poderes", "O caminho", "Corações"};
    static final String[] CATEGORIES = {"Corpo", "Instinto", "Território", "Descoberta", "Domínio"};
    static final int[] CATEGORY_COLOURS = {0xE0705A, 0xE8B84A, 0x8CBF5A, 0x5AB4D8, 0xB48CE8};
    private static final Item[] CATEGORY_ICONS = {Items.GOLDEN_APPLE, Items.IRON_SWORD, Items.CAMPFIRE, Items.COMPASS, Items.NETHER_STAR};
    private static final int ACTIVE = 0, LIVED = 1, SETTLED = 2, USED = 3;                 // LineageMemories
    private static List<Race> races;

    private final boolean sample;
    private CompoundTag known = new CompoundTag();
    private int race, own = -1, current, stage, tab;
    private static boolean bare;                                                       // the body without armour nor held things, while the game is open
    private float scroll, reach, underline = -1, underWide;
    private long changed = opened, bloomed = -10000;
    private LineageGallery.Portrait portrait;
    private final Map<String, Float> shown = new HashMap<>();                              // bars grow to where they are
    private int page;                                                                  // page: where the open page begins
    private List<LineageGifts.Gift> gifts;

    static List<Race> book() {
        if (races == null) races = load();
        return races;
    }

    /** words: "[exemplo] [raça] [0-10] [aba 0-5]", all optional. */
    static boolean open(String words) {
        if (book().isEmpty()) return false;
        Minecraft.getInstance().setScreen(new LineageScreen(words.trim().isEmpty() ? new String[0] : words.trim().split(" ")));
        return true;
    }

    /** Place of this character's lineage in the book, or -1: the server's word, or the race team it keeps for everyone. */
    static int ownRace() {
        String key = LineageNet.client.getString("race");
        for (int i = 0; i < book().size(); i++) if (races.get(i).key.equals(key)) return i;
        String t = team();
        return t.startsWith("draconic") ? 0 : t.startsWith("fiend") ? 1 : t.startsWith("ent") ? 2 : t.startsWith("elf") ? 3 : t.startsWith("fallen") ? 4 : -1;
    }

    private static String team() {
        LocalPlayer p = Minecraft.getInstance().player;
        String team = p == null || p.getTeam() == null ? "" : p.getTeam().getName();
        return team.startsWith("hf_") && team.lastIndexOf('.') > 0 ? team.substring(3) : "";
    }

    LineageScreen(String[] words) {
        super(Component.literal("Linhagem"));
        int at = 0;
        sample = words.length > 0 && words[0].equals("exemplo");
        if (sample) at++;
        own = ownRace();
        race = Math.max(own, 0);
        if (at < words.length) for (int i = 0; i < races.size(); i++) if (races.get(i).key.equals(words[at])) race = i;
        if (sample) { own = race; current = 1; known = example(race == 4); }
        else {
            known = LineageNet.client;
            current = stageNow();
        }
        stage = own == race ? Math.min(current + 1, LAST) : 0;
        if (at + 1 < words.length) stage = Mth.clamp(Integer.parseInt(words[at + 1]), 0, LAST);
        if (at + 2 < words.length) tab = Mth.clamp(Integer.parseInt(words[at + 2]), 0, TABS.length - 1);
        else if (hearted() && !carried().isEmpty()) {                                  // the first thing he wants to know: what beats in him
            tab = HEARTS;
            if (at + 1 >= words.length) stage = current;
        }
        if (!tabs().contains(tab)) tab = 0;
        look();
    }

    private int stageNow() {
        if (known.contains("tier")) return Mth.clamp(known.getInt("tier"), 0, LAST - 1);
        String t = team();
        return own < 0 || t.isEmpty() ? 0 : Mth.clamp(t.charAt(t.length() - 1) - '0', 0, APEX);
    }

    private static CompoundTag example(boolean fallen) {
        CompoundTag t = new CompoundTag(), m = new CompoundTag();
        t.putBoolean("on", true);
        String[] ids = {"2.0", "2.1", "2.2", "2.3"};
        int[] n = {9999, 9999, 2, 1}, s = {SETTLED, LIVED, ACTIVE, ACTIVE};
        for (int i = fallen ? 3 : 0; i < 4; i++) {
            CompoundTag o = new CompoundTag();
            o.putInt("n", n[i]);
            o.putInt("s", s[i]);
            m.put(fallen ? "2.0" : ids[i], o);
        }
        t.put("m", m);
        t.putInt("have", 1);
        t.putInt("kinds", 1);
        t.putString("first", "2.1");
        t.putInt("wait", 2);
        return t;
    }

    private static List<Race> load() {
        List<Race> out = new ArrayList<>();
        try (var in = new InputStreamReader(LineageScreen.class.getResourceAsStream("/heartforge_gallery/linhagens.json"), StandardCharsets.UTF_8)) {
            for (var e : JsonParser.parseReader(in).getAsJsonObject().entrySet()) {
                JsonObject r = e.getValue().getAsJsonObject();
                List<Stage> stages = new ArrayList<>();
                for (JsonElement el : r.getAsJsonArray("etapas")) {
                    JsonObject s = el.getAsJsonObject();
                    List<Ask> asks = new ArrayList<>();
                    for (JsonElement a : s.getAsJsonArray("pede")) {
                        var w = a.getAsJsonArray();
                        asks.add(w.size() < 6 ? new Ask(w.get(0).getAsString(), w.get(1).getAsString(), 0, "", false, "")
                                : new Ask(w.get(0).getAsString(), w.get(1).getAsString(), w.get(2).getAsInt(), w.get(3).getAsString(), w.get(4).getAsInt() == 1, w.get(5).getAsString()));
                    }
                    String[] rite = s.has("rito") ? strings(s, "rito").toArray(new String[0]) : null;
                    stages.add(new Stage(s.get("nome").getAsString(), s.get("era").getAsString(), s.get("tema").getAsString(), asks, strings(s, "da"), strings(s, "guarda"),
                            strings(s, "pesa"), strings(s, "pesava"), s.has("livra") ? s.get("livra").getAsString() : null, s.get("bastam").getAsInt(),
                            s.get("categorias").getAsInt(), s.get("antigas").getAsInt(), s.has("ritmo") ? s.get("ritmo").getAsInt() : 0, rite,
                            s.has("hoje") ? s.get("hoje").getAsString() : null));
                }
                List<String[]> how = new ArrayList<>();
                for (JsonElement a : r.getAsJsonArray("como")) how.add(new String[]{a.getAsJsonArray().get(0).getAsString(), a.getAsJsonArray().get(1).getAsString()});
                out.add(new Race(e.getKey(), r.get("nome").getAsString(), r.get("cor").getAsInt(), r.get("lar").getAsString(), how, stages));
            }
        } catch (Exception ex) {
            com.mojang.logging.LogUtils.getLogger().warn("Lineage texts unreadable", ex);
        }
        return out;
    }

    private static List<String> strings(JsonObject o, String key) {
        List<String> out = new ArrayList<>();
        for (JsonElement a : o.getAsJsonArray(key)) out.add(a.getAsString());
        return out;
    }

    // ---- state
    private Race race() { return races.get(race); }

    private Stage stage() { return race().stages.get(stage); }

    private boolean mine() { return own == race; }

    /** The last form of this race that can be reached by now: from there on the book only tells. */
    static int reach(int race) {
        int n = APEX;
        List<Stage> s = races.get(race).stages;
        while (n + 1 < LAST && !s.get(n + 1).asks.isEmpty() && s.get(n + 1).asks.get(0).target > 0) n++;
        return n;
    }

    private boolean lived(int s) { return mine() && s <= current; }

    /** Is this the form the character is walking to, with memories (or trials) that count? */
    private boolean walking() { return mine() && stage == current + 1 && stage <= reach(race) && (known.getBoolean("on") || trial(stage())); }

    private static boolean trial(Stage s) { return s.need == 1; }

    private int state(int s, int i) { return !mine() ? ACTIVE : known.getCompound("m").getCompound(s + "." + i).getInt("s"); }

    private int far(int s, int i) {
        Ask a = race().stages.get(s).asks.get(i);
        return !mine() ? 0 : state(s, i) != ACTIVE ? a.target : Math.min(a.target, known.getCompound("m").getCompound(s + "." + i).getInt("n"));
    }

    private void look() {
        portrait = LineageGallery.portrait(race, stage);
        gifts = null;
        scroll = 0;
        changed = Util.getMillis();
    }

    private void go(int to) {
        if (to < 0 || to > LAST || to == stage) return;
        stage = to;
        click(1f + to * 0.05f);
        look();
    }

    private void turnTo(int r) {
        if (r == race) return;
        race = r;
        if (!tabs().contains(tab)) tab = 0;
        stage = mine() ? Math.min(current + 1, LAST) : Math.min(stage, LAST);
        click(0.8f);
        look();
    }

    private void show(int t) {
        if (t == tab) return;
        tab = t;
        scroll = 0;
        changed = Util.getMillis();
        click(1.2f);
        if (t == HEARTS && stage != current) {                                         // they beat in the body he has now
            stage = current;
            look();
        }
    }

    private void undress() {
        bare = !bare;
        repaint();                                                                     // at once, not at the next painting
        click(1.4f);
    }

    private void click(float pitch) {
        minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.AMETHYST_BLOCK_HIT, pitch, 0.5f));
    }

    @Override
    public void tick() {
        if (portrait != null) portrait.tick();
        if (sample || known == LineageNet.client) return;
        known = LineageNet.client;                                                     // the server spoke: the page follows
        int is = ownRace(), before = current;
        if (is != own) {
            own = is;
            race = Math.max(is, 0);
            if (!tabs().contains(tab)) tab = 0;
            current = stageNow();
            stage = Math.min(current + 1, LAST);
            look();
            return;
        }
        current = stageNow();
        if (current > before && mine()) {                                              // a new form: see it before anything else
            stage = current;
            tab = GIFTS;
            look();
            bloomed = Util.getMillis();
            minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.PLAYER_LEVELUP, 0.6f, 0.8f));
        }
    }

    @Override
    public boolean isPauseScreen() { return false; }

    // ---- drawing
    /** The race's colour, light enough to be read. */
    private int bright() { return 0xFF000000 | mix(race().colour, 0xFFFFFF, race == 4 ? 0.45f : 0.2f); }

    private int panelX() { return (int) (width * 0.41f); }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partial) {
        backdrop(g, race().colour, 0, panelX(), height - BOTTOM);
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partial) {
        mx = mouseX;
        my = mouseY;
        hits.clear();
        renderBackground(g, mouseX, mouseY, partial);
        body(g);
        g.pose().pushPose();
        g.pose().translate(0, 0, 400);                                                 // wings may come this close
        top(g);
        path(g);
        panel(g);
        bloom(g);
        g.pose().popPose();
        curtain(g);
    }

    private void top(GuiGraphics g) {
        g.fillGradient(0, 0, width, TOP, 0xB0000000, 0x40000000);
        g.fill(0, TOP - 1, width, TOP, alpha(race().colour, 0.45f));
        words(g, race().name, 10, 6, 1.4f, bright(), false);
        int x = 10 + (int) (font.width(race().name) * 1.4f) + 8;
        String where = sample ? "Exemplo" : mine() ? "A sua linhagem" : "Linhagem alheia", other = "Origem e ofício";
        int ow = font.width(other) + 12, ox = width - 5 * 16 - ow - 16;
        boolean way = gifted() && !sample && x + ow < ox;
        if (x + font.width(where) < (way ? ox : width - 5 * 16) - 12) words(g, where, x, 9, 1f, sample ? 0xFFE8B84A : SOFT, false);
        if (way) {
            Hit h = new Hit(ox, 4, ow, 15, LineageHud::origins);
            hits.add(h);
            frame(g, ox, 4, ow, 15, h.in(mx, my) ? 0x30FFFFFF : 0x18FFFFFF, 0x40FFFFFF);
            g.drawString(font, other, ox + 6, 8, h.in(mx, my) ? TEXT : SOFT, false);
        }
        x = width - 14;
        String hover = null;
        for (int i = races.size() - 1; i >= 0; i--, x -= 16) {
            boolean over = mx >= x - 8 && mx < x + 8 && my < TOP;
            if (over) hover = races.get(i).name;
            int c = races.get(i).colour;
            diamond(g, x, 11, i == race ? 6 : 5, i == race ? 0xFFFFFFFF : alpha(c, over ? 0.9f : 0.35f));
            diamond(g, x, 11, i == race ? 5 : 4, 0xFF000000 | (i == race || over ? c : mix(c, 0x0A090C, 0.55f)));
            int to = i;
            hits.add(new Hit(x - 8, 0, 16, TOP, () -> turnTo(to)));
        }
        if (hover != null) {
            int hw = font.width(hover) + 10;
            frame(g, width - hw - 6, TOP + 1, hw, 14, 0xF0100E13, bright());
            g.drawString(font, hover, width - hw - 1, TOP + 4, TEXT, false);
        }
    }

    private void body(GuiGraphics g) {
        int w = panelX(), cx = w / 2, floor = height - BOTTOM - 26;
        pedestal(g, cx, floor, w, race().colour);
        idle();
        if (portrait != null && portrait.ready()) {
            g.enableScissor(0, TOP, w, height - BOTTOM);
            paint(g, 0, w, height - BOTTOM, portrait, () -> portrait.draw(g, cx, floor, w - 8, floor - TOP - 6, yaw, bare, !beating().isEmpty()));       // with a taken heart, the one that beats in him
            g.disableScissor();
        } else words(g, "...", cx, height / 2f, 1f, FAINT, true);
        RenderSystem.disableDepthTest();
        RenderSystem.enableDepthTest();
        int y = height - BOTTOM - 14;
        String text = bare ? "Mostrar armadura e itens" : "Ocultar armadura e itens";
        int bw = font.width(text) + 12;
        Hit h = new Hit(cx - bw / 2, y - 4, bw, 15, this::undress);
        hits.add(h);
        g.pose().pushPose();
        g.pose().translate(0, 0, 400);
        frame(g, h.x(), h.y(), bw, 15, h.in(mx, my) ? 0x30FFFFFF : 0x18FFFFFF, 0x40FFFFFF);
        g.drawString(font, text, h.x() + 6, y, h.in(mx, my) ? TEXT : SOFT, false);
        g.pose().popPose();
    }

    private void path(GuiGraphics g) {
        int y0 = height - BOTTOM, y = y0 + 17, left = 24, step = (width - 2 * left) / LAST;
        g.fillGradient(0, y0, width, height, 0x60000000, 0xC0000000);
        g.fill(0, y0, width, y0 + 1, alpha(race().colour, 0.45f));
        int c = race().colour, dim = mix(c, 0x16141A, 0.75f);
        int here = mine() ? current : -1;
        String hover = null;
        for (int i = 0; i < LAST; i++) {
            int x = left + i * step;
            g.fill(x, y, x + step, y + 1, 0xFF000000 | (i < here ? c : dim));
            if (i == here && walking(i + 1)) g.fill(x, y, x + (int) (step * part()), y + 1, 0xFF000000 | c);   // how much of the next form is lived
        }
        for (int i = 0; i <= LAST; i++) {
            int x = left + i * step, r = i == LAST ? 7 : i == stage ? 6 : 4;
            Hit h = new Hit(x - step / 2, y0 + 4, step, BOTTOM - 4, null);
            boolean over = h.in(mx, my);
            int to = i;
            hits.add(new Hit(h.x(), h.y(), h.w(), h.h(), () -> go(to)));
            if (i == stage) {
                float p = 0.35f + 0.2f * Mth.sin(Util.getMillis() / 380f);
                diamond(g, x, y, r + 4, alpha(c, p));
            }
            diamond(g, x, y, r + 1, i == stage ? 0xFFFFFFFF : over ? bright() : 0xFF000000 | mix(c, 0x16141A, i <= here ? 0.2f : 0.55f));
            diamond(g, x, y, r, i <= here ? 0xFF000000 | c : 0xFF000000 | mix(0x0D0B10, c, i == stage || over ? 0.35f : 0.12f));
            String era = race().stages.get(i).era;
            boolean apex = i == APEX && race().stages.get(i).kinds > 0;
            String under = i == LAST ? "" : i > APEX ? era : i == 0 ? "·" : apex ? "Ápice" : String.valueOf(i);
            words(g, under, x, y + 12, apex ? 0.8f : 1f, i == stage ? TEXT : FAINT, true);
            if (over && i != stage) hover = race().stages.get(i).name;
        }
        if (hover != null) {
            int w = font.width(hover) + 10, x = Mth.clamp(mx - w / 2, 4, width - w - 4);
            frame(g, x, y0 - 14, w, 14, 0xF0100E13, bright());
            g.drawString(font, hover, x + 5, y0 - 11, TEXT, false);
        }
    }

    private static final List<String> ROMAN = List.of("I", "II", "III", "IV", "V", "VI", "VII", "VIII");

    private boolean walking(int s) { return mine() && s == current + 1 && s <= reach(race) && (known.getBoolean("on") || trial(race().stages.get(s))); }

    /** 0..1 of the form being walked to. */
    private float part() {
        Stage s = race().stages.get(Math.min(reach(race), current + 1));
        return trial(s) ? far(current + 1, 0) / (float) Math.max(1, s.asks.get(0).target) : Math.min(1f, known.getInt("have") / (float) s.need);
    }

    private void panel(GuiGraphics g) {
        Stage s = stage();
        int x = panelX(), w = width - x - 10, y = TOP + 7;
        String status = null;
        int tone = SOFT;
        if (mine() && stage == current) { status = "É o que você é"; tone = bright(); }
        else if (lived(stage)) status = "Já vivido";
        else if (walking(stage)) { status = "O próximo passo"; tone = 0xFF000000 | GOLD; }
        else if (stage > reach(race)) status = "Ainda dorme";
        int sw = status == null ? 0 : font.width(status) + 10;
        words(g, s.name, x, y, Math.min(1.6f, (w - sw - 6) / (float) Math.max(1, font.width(s.name))), 0xFFFFFFFF, false);
        if (status != null) {
            frame(g, x + w - sw, y, sw, 13, alpha(tone, 0.14f), alpha(tone, 0.7f));
            g.drawString(font, status, x + w - sw + 5, y + 3, tone, false);
        }
        y += 16;
        g.drawString(font, (s.era.isEmpty() ? "" : "Era " + s.era + " · ") + s.theme, x, y, bright(), true);
        y = progress(g, s, x, y + 12, w);

        List<Integer> tabs = tabs();
        int sum = 0;
        for (int i : tabs) sum += font.width(TABS[i]);
        int pad = Mth.clamp((w - sum) / tabs.size(), 4, 16), tx = x;
        for (int i : tabs) {
            int tw = font.width(TABS[i]) + pad, to = i;
            Hit h = new Hit(tx, y, tw, 15, () -> show(to));
            hits.add(h);
            boolean on = tab == i, over = h.in(mx, my);
            int c = i == GIFTS ? GOOD : i == BURDENS ? BAD : race().colour;
            if (over && !on) g.fill(tx, y, tx + tw, y + 14, 0x18FFFFFF);
            g.drawString(font, TABS[i], tx + pad / 2, y + 3, on ? 0xFFFFFFFF : over ? TEXT : SOFT, false);
            if (on) {                                                                  // the mark slides to the open page
                if (underline < 0) { underline = tx; underWide = tw; }
                underline += (tx - underline) * 0.25f;
                underWide += (tw - underWide) * 0.25f;
                g.fillGradient((int) underline, y, (int) (underline + underWide), y + 14, alpha(c, 0f), alpha(c, 0.28f));
                g.fill((int) underline, y + 13, (int) (underline + underWide), y + 15, 0xFF000000 | mix(c, 0xFFFFFF, 0.2f));
            }
            tx += tw;
        }
        g.fill(x, y + 15, x + w, y + 16, 0x28FFFFFF);
        y += 17;

        page = y;
        int bottom = height - BOTTOM - 4, room = bottom - y;
        g.enableScissor(x - 4, y, x + w + 5, bottom);
        int from = y + 4 - Math.round(scroll), inner = w - 6;
        int end = switch (tab) {
            case MEMORIES -> asks(g, x, from, inner);
            case GIFTS -> gives(g, x, from, inner);
            case BURDENS -> weighs(g, x, from, inner);
            case POWERS -> gifts(g, x, from, inner);
            case HEARTS -> hearts(g, x, from, inner);
            default -> way(g, x, from, inner);
        };
        g.disableScissor();
        reach = Math.max(0, end - from + 8 - room);
        scroll = Mth.clamp(scroll, 0, reach);
        if (reach > 0) {
            int bar = Math.max(12, room * room / (room + (int) reach)), at = y + (int) ((room - bar) * scroll / reach);
            g.fill(x + w + 2, y, x + w + 4, bottom, 0x30FFFFFF);
            g.fill(x + w + 2, at, x + w + 4, at + bar, bright());
        }
    }

    /** The game rule gave the hunt back: here kills, and not memories, bring this form. */
    private boolean byHunt(Stage s) { return mine() && stage <= APEX && !lived(stage) && !trial(s) && known.contains("on") && !known.getBoolean("on"); }

    /** How near this form is: one cell per memory, and the call once there are enough. */
    private int progress(GuiGraphics g, Stage s, int x, int y, int w) {
        if (stage == 0 || stage == LAST || byHunt(s)) return y + 2;
        boolean now = walking(stage), done = lived(stage);
        if (now && !trial(s) && known.getBoolean("ready")) {
            float p = 0.5f + 0.5f * Mth.sin(Util.getMillis() / 260f);
            int c = race().colour;
            Hit h = new Hit(x, y, w, 20, this::awaken);
            hits.add(h);
            g.fill(x - 2, y - 2, x + w + 2, y + 22, alpha(c, 0.10f + 0.18f * p));
            g.fillGradient(x, y, x + w, y + 20, 0xFF000000 | mix(c, 0x120E14, h.in(mx, my) ? 0.15f : 0.45f), 0xFF000000 | mix(c, 0x120E14, h.in(mx, my) ? 0.35f : 0.7f));
            int glint = x + (int) ((Util.getMillis() / 5) % (w + 60)) - 30;
            for (int i = 0; i < 24; i++) if (glint + i > x && glint + i < x + w) g.fill(glint + i, y, glint + i + 1, y + 20, alpha(0xFFFFFF, 0.16f * Mth.sin(i / 24f * Mth.PI)));
            words(g, "Despertar esta forma", x + w / 2f, y + 6, 1f, 0xFFFFFFFF, true);
            return y + 26;
        }
        String left, right = "";
        int cells = trial(s) ? s.asks.get(0).target : s.need, full, wait = 0;
        if (cells == 0) cells = 1;
        if (done) { full = cells; left = "Lembranças assentadas no corpo"; }
        else if (trial(s)) {
            full = now ? far(stage, 0) : 0;
            left = now && known.getBoolean("early") ? "O mundo ainda não chegou à era desta prova" : full + " de " + cells + " " + s.asks.get(0).unit;
        } else if (now) {
            full = Math.min(cells, known.getInt("have"));
            for (int f = 1; f <= stage; f++) for (int i = 0; i < race().stages.get(f).asks.size(); i++) if (state(f, i) == LIVED) wait++;
            left = known.getInt("rite") == 0 && s.rite != null ? "Falta o Rito" : known.getInt("rite") == 2 && full >= cells ? "O mundo ainda não chegou à era desta forma" : known.getInt("rite") > 3 ? "O Rito ainda dorme" : full + " de " + cells + " lembranças";
            right = Math.min(known.getInt("kinds"), s.kinds) + " de " + s.kinds + " naturezas";
            if (wait > 0) {
                int d = known.getInt("wait");
                right = d <= 1 ? "a próxima assenta ao amanhecer" : "a próxima assenta em " + d + " amanheceres";
            }
        } else {
            full = 0;
            left = "Pede " + cells + " lembranças, de " + s.kinds + " naturezas" + (s.rite != null ? ", e um Rito" : "");
        }
        int gap = 3, cw = (w - gap * (cells - 1)) / cells, cx = x;
        for (int i = 0; i < cells; i++, cx += cw + gap) {
            int c = race().colour;
            float grow = Mth.clamp((Util.getMillis() - changed) / 90f - i * 1.5f, 0f, 1f);
            g.fill(cx, y, cx + cw, y + 5, 0x38FFFFFF);
            if (i < full) g.fillGradient(cx, y, cx + (int) (cw * grow), y + 5, 0xFF000000 | mix(c, 0xFFFFFF, 0.3f), 0xFF000000 | c);
            else if (i < full + wait) g.fill(cx, y, cx + cw, y + 5, alpha(GOLD, 0.35f + 0.25f * Mth.sin(Util.getMillis() / 420f)));
        }
        g.drawString(font, left, x, y + 8, done ? SOFT : TEXT, false);
        if (font.width(left) + font.width(right) + 10 < w) g.drawString(font, right, x + w - font.width(right), y + 8, wait > 0 ? 0xFF000000 | GOLD : SOFT, false);
        return y + 20;
    }

    private void awaken() {
        click(0.6f);
        if (!sample && minecraft.getConnection() != null && minecraft.getConnection().hasChannel(LineageNet.Accept.TYPE)) PacketDistributor.sendToServer(new LineageNet.Accept(true));
    }

    /** The new form opens: a ring of light from the body, and its name. */
    private void bloom(GuiGraphics g) {
        float t = (Util.getMillis() - bloomed) / 2600f;
        if (t < 0 || t >= 1) return;
        int cx = panelX() / 2, cy = (TOP + height - BOTTOM) / 2, c = mix(race().colour, 0xFFFFFF, 0.4f);
        g.fill(0, 0, width, height, alpha(c, 0.75f * (float) Math.pow(1 - Math.min(1f, t * 2.2f), 2)));
        for (int k = 0; k < 3; k++) {
            float r = (t * 1.4f - k * 0.12f) * width * 0.7f;
            if (r > 0) for (int i = 0; i < 180; i++) {
                double a = i * Math.PI / 90;
                int px = cx + (int) (Math.cos(a) * r), py = cy + (int) (Math.sin(a) * r);
                g.fill(px, py, px + 2, py + 2, alpha(c, (1 - t) * (0.8f - k * 0.2f)));
            }
        }
        words(g, stage().name, cx, cy - 8 - 14 * t, 2f, alpha(0xFFFFFF, Math.min(1f, (1 - t) * 2.5f)) | 0x05000000, true);
    }


    private int heading(GuiGraphics g, String title, int x, int y, int w, int tone) {
        g.drawString(font, title, x, y, 0xFF000000 | mix(tone, 0xFFFFFF, 0.2f), false);
        g.fill(x + font.width(title) + 5, y + 4, x + w, y + 5, alpha(tone, 0.3f));
        return y + 13;
    }

    /** Cards come in one after another. */
    private int slide(int i) {
        float in = Mth.clamp((Util.getMillis() - changed - i * 45L) / 200f, 0f, 1f);
        return Math.round((1 - in) * (1 - in) * 26f);
    }

    private int asks(GuiGraphics g, int x, int y, int w) {
        Stage s = stage();
        if (stage == 0) return wrap(g, "Aqui a história começa. Nada é pedido a quem nasce.", x, y, w, SOFT);
        if (stage == LAST) y = wrap(g, "A Encarnação não é um degrau: é um chamado. Para que ela venha:", x, y, w, SOFT) + 4;
        else if (stage > reach(race)) y = wrap(g, "Este trecho do caminho ainda dorme. O que se lê aqui é o que se conta dele.", x, y, w, FAINT) + 4;
        else if (byHunt(s)) return hunt(g, s, x, y, w);
        else if (walking(stage) && known.getInt("hunt") > 0)
            y = wrap(g, "A caça de outros tempos já vale por " + (known.getInt("hunt") == 1 ? "uma lembrança" : known.getInt("hunt") + " lembranças") + ".", x, y, w, 0xFF000000 | GOLD) + 4;
        for (int i = 0; i < s.asks.size(); i++) y = card(g, s, i, x + slide(i), y, w);
        if (s.old > 0 && stage <= APEX && !lived(stage)) y = wrap(g, "Uma lembrança que sobrou de uma forma anterior também pode servir aqui.", x, y + 1, w, FAINT) + 2;
        if (walking(stage)) y = wrap(g, "Toque numa lembrança para acompanhá-la durante a jornada.", x, y + 1, w, FAINT) + 2;
        if (s.rite != null) {
            List<FormattedCharSequence> lines = font.split(Component.literal(s.rite[1]), w - 14);
            int h = 20 + lines.size() * 10;
            y += 3;
            frame(g, x, y, w, h, alpha(race().colour, 0.12f), alpha(race().colour, 0.8f));
            g.drawString(font, "Rito · " + s.rite[0], x + 7, y + 5, bright(), false);
            int ly = y + 17;
            for (FormattedCharSequence l : lines) { g.drawString(font, l, x + 7, ly, TEXT, false); ly += 10; }
            String now = !walking(stage) || !known.contains("rite") ? null : switch (known.getInt("rite")) {
                case 0 -> "O covil espera";
                case 1 -> "Antes, as lembranças";
                case 2 -> "O mundo ainda é jovem";
                case 3 -> "Cumprido";
                default -> known.getInt("rite") == 4 ? "De novo ao amanhecer" : "De novo em " + (known.getInt("rite") - 3) + " amanheceres";
            };
            if (now != null) g.drawString(font, now, x + w - 6 - font.width(now), y + 5, known.getInt("rite") == 3 ? 0xFF000000 | GOOD : 0xFF000000 | GOLD, false);
            y += h + 3;
        }
        return y;
    }

    /** One memory: its nature, what it is, how it is lived and how far it went. */
    private int card(GuiGraphics g, Stage s, int i, int x, int y, int w) {
        Ask a = s.asks.get(i);
        int nature = List.of(CATEGORIES).indexOf(a.nature), tone = nature < 0 ? race().colour : CATEGORY_COLOURS[nature];
        boolean counted = a.target > 0;
        int state = lived(stage) && state(stage, i) == ACTIVE ? -1 : state(stage, i);
        List<FormattedCharSequence> title = font.split(Component.literal(a.text), w - 32), how = counted && state <= ACTIVE ? font.split(Component.literal(a.how), w - 32) : List.of();
        int h = (counted ? 32 : 18) + title.size() * 10 + how.size() * 10 - (how.isEmpty() && counted ? 2 : 0);
        if (y + h < page || y > height - BOTTOM) return y + h + 4;                 // out of sight
        String id = stage + "." + i;
        boolean followed = mine() && id.equals(LineageHud.followed()), can = walking(stage) && state == ACTIVE;
        int cardTop = Math.max(y, page);
        Hit hit = new Hit(x, cardTop, w, Math.min(y + h, height - BOTTOM - 4) - cardTop, () -> { LineageHud.follow(id); click(1.5f); });
        boolean over = can && hit.in(mx, my);
        if (can) hits.add(hit);
        boolean kept = state >= SETTLED;
        g.fillGradient(x, y, x + w, y + h, alpha(mix(tone, 0x0C0A0F, kept ? 0.62f : 0.86f), over ? 0.95f : 0.78f), alpha(0x0C0A0F, 0.7f));
        g.fill(x, y, x + 2, y + h, 0xFF000000 | (kept || state == LIVED ? tone : mix(tone, 0x15131A, 0.35f)));
        if (over || followed) {
            int edge = followed ? alpha(GOLD, 0.8f) : 0x50FFFFFF;
            g.fill(x + 2, y, x + w, y + 1, edge);
            g.fill(x + 2, y + h - 1, x + w, y + h, edge);
            g.fill(x + w - 1, y, x + w, y + h, edge);
        }
        g.pose().pushPose();
        g.pose().translate(x + 6, y + 4, 0);
        g.pose().scale(1f, 1f, 0.01f);
        g.renderItem(new ItemStack(nature < 0 ? Items.ECHO_SHARD : CATEGORY_ICONS[nature]), 0, 0);
        g.pose().popPose();
        int tx = x + 26, ty = y + 4;
        g.drawString(font, a.nature, tx, ty, 0xFF000000 | mix(tone, 0xFFFFFF, 0.15f), false);
        String chip = !counted ? "" : switch (state) {
            case LIVED -> id.equals(known.getString("first")) ? known.getInt("wait") <= 1 ? "Assenta ao amanhecer" : "Assenta em " + known.getInt("wait") + " amanheceres" : "Espera a vez de assentar";
            case SETTLED -> "Assentada";
            case USED -> "Parte de você";
            case ACTIVE -> followed ? "Acompanhando" : a.whole ? "De uma só vez" : "Soma aos poucos";
            default -> "Ficou para trás";
        };
        int ct = state == LIVED || followed ? 0xFF000000 | GOLD : kept ? 0xFF000000 | GOOD : FAINT;
        g.drawString(font, chip, x + w - 6 - font.width(chip), ty, ct, false);
        ty += 11;
        for (FormattedCharSequence l : title) { g.drawString(font, l, tx, ty, kept || state < 0 ? SOFT : TEXT, false); ty += 10; }
        for (FormattedCharSequence l : how) { g.drawString(font, l, tx, ty, SOFT, false); ty += 10; }
        if (counted) {
            int far = state < 0 ? 0 : far(stage, i);
            String n = kept || state == LIVED ? "Vivida" : far + " de " + a.target + " " + a.unit;
            int nw = font.width(n), bw = w - 32 - Math.max(70, nw + 8), to = ty + 4;
            float is = shown.merge(race + ":" + id, 0f, (was, z) -> was + (far / (float) a.target - was) * 0.12f);
            g.fill(tx, to, tx + bw, to + 3, 0x40FFFFFF);
            int fill = Math.round(bw * is);
            g.fill(tx, to, tx + fill, to + 3, 0xFF000000 | mix(tone, 0xFFFFFF, 0.1f));
            if (fill > 0 && state == ACTIVE) g.fill(tx + fill - 1, to - 1, tx + fill + 1, to + 4, alpha(0xFFFFFF, 0.5f + 0.4f * Mth.sin(Util.getMillis() / 300f)));
            g.drawString(font, n, x + w - 6 - nw, ty + 1, far > 0 || kept ? TEXT : FAINT, false);
        }
        return y + h + 4;
    }

    /** Where the memories are asleep, the hunt still changes the body. */
    private int hunt(GuiGraphics g, Stage s, int x, int y, int w) {
        int[] kills = gifted() && stage == current + 1 && !sample ? LineageGifts.hunt(stage) : null;
        if (kills == null) return wrap(g, "Nesta terra o corpo ainda muda pela caça: " + s.today + ".", x, y, w, FAINT) + 4;
        g.drawString(font, "Nesta terra o corpo muda pela caça", x, y, SOFT, false);
        String n = String.format(java.util.Locale.forLanguageTag("pt-BR"), "%,d de %,d", kills[0], kills[1]);
        g.drawString(font, n, x + w - font.width(n), y, TEXT, false);
        g.fill(x, y + 11, x + w, y + 14, 0x40FFFFFF);
        g.fill(x, y + 11, x + (int) (w * Mth.clamp(kills[0] / (float) kills[1], 0f, 1f)), y + 14, bright());
        return y + 20;
    }

    /** "Name: text" with the name in colour, on a card with a mark of gain or loss. */
    private int line(GuiGraphics g, String text, boolean gain, boolean fresh, int i, int x, int y, int w) {
        int tone = gain ? GOOD : BAD, cut = text.indexOf(": ");
        String name = cut > 0 ? text.substring(0, cut) : null, rest = cut > 0 ? Character.toUpperCase(text.charAt(cut + 2)) + text.substring(cut + 3) : text;
        List<FormattedCharSequence> lines = font.split(Component.literal(rest), w - 26);
        int h = 7 + lines.size() * 10 + (name == null ? 0 : 11);
        x += slide(i);
        g.fillGradient(x, y, x + w, y + h, alpha(mix(tone, 0x0C0A0F, fresh ? 0.78f : 0.93f), 0.8f), alpha(0x0C0A0F, 0.65f));
        g.fill(x, y, x + 2, y + h, alpha(tone, fresh ? 1f : 0.35f));
        int cx = x + 12, cy = y + h / 2;
        for (int k = 0; k < 4; k++) {                                                  // an arrow up, or down
            int ly = gain ? cy - 2 + k : cy + 1 - k;
            g.fill(cx - k, ly, cx + k + 1, ly + 1, alpha(tone, fresh ? 1f : 0.45f));
        }
        int ty = y + 4;
        if (name != null) { g.drawString(font, name, x + 22, ty, fresh ? 0xFF000000 | mix(tone, 0xFFFFFF, 0.35f) : SOFT, false); ty += 11; }
        for (FormattedCharSequence l : lines) { g.drawString(font, l, x + 22, ty, fresh ? TEXT : SOFT, false); ty += 10; }
        return y + h + 3;
    }

    /** The pages of this lineage, in the order they are shown: the one of the hearts only for who has them. */
    private List<Integer> tabs() {
        List<Integer> out = new ArrayList<>();
        if (hearted()) out.add(HEARTS);
        for (int i = MEMORIES; i <= PATH; i++) if (i != POWERS || gifted()) out.add(i);
        return out;
    }

    /** Is this his own lineage, the one that takes hearts? */
    private boolean hearted() { return mine() && !sample && race().key.equals("fallen"); }

    /** The hearts he carries now, oldest first. */
    private static List<String> carried() {
        LocalPlayer p = Minecraft.getInstance().player;
        return p == null ? List.of() : TakenHearts.held(p);
    }

    /** The same, only where his own form is shown. */
    private List<String> beating() { return hearted() && stage == current ? carried() : List.of(); }

    private static final int[] NATURE_COLOURS = {0xD8433F, 0x3E9BD8, 0xF08A32, 0xA9B8A0, 0xB9A27C, 0x6DBB4F, 0x9A6BFF};     // TakenKinds.Nature

    /** What beats in him: each heart with what it gives and what it takes, what they make together and what they do to the body. */
    private int hearts(GuiGraphics g, int x, int y, int w) {
        List<String> hearts = carried();
        int room = Math.max(TakenHearts.slots(minecraft.player), hearts.size()), i = 0;
        y = heading(g, "O que bate no seu peito", x, y, w, race().colour);
        for (String h : hearts) {
            var kind = dev.porting.balance.tier.TakenKinds.ALL.get(h);
            String mark = hearts.size() == room && i == 0 ? "Sai se outro entrar" : "";
            y = heart(g, new ItemStack(item(h)), item(h).getDescription().getString(), said("nature." + kind.nature().name().toLowerCase(java.util.Locale.ROOT)),
                    NATURE_COLOURS[kind.nature().ordinal()], mark, said(h + ".gift"), said(h + ".curse"), x + slide(i++), y, w);
        }
        if (hearts.isEmpty()) y = wrap(g, "O peito está vazio. Coma o coração de um grande chefe: ele passa a bater em você, com um dom e uma maldição, até você cair.", x, y, w, TEXT) + 4;
        for (int k = hearts.size(); k < room; k++) {
            int sx = x + slide(i++);
            frame(g, sx, y, w, 18, 0x10FFFFFF, 0x30FFFFFF);
            g.drawString(font, hearts.isEmpty() ? "Um lugar vazio" : "Ainda cabe outro coração", sx + 8, y + 5, FAINT, false);
            y += 21;
        }
        var chords = TakenHearts.chords(hearts);
        if (!chords.isEmpty()) {
            y = heading(g, "O que eles fazem juntos", x, y + 4, w, GOLD);
            for (String c : chords) y = line(g, "Acorde, " + said("chord." + c) + ": " + said("chord." + c + ".does"), true, true, i++, x, y, w);
        }
        y = heading(g, "O que fazem ao corpo", x, y + 4, w, mix(race().colour, 0x808080, 0.4f));
        boolean thirst = false, blood = false;
        for (String h : hearts) {
            thirst |= dev.porting.balance.tier.TakenKinds.ALL.get(h).thirst();
            blood |= dev.porting.balance.tier.TakenKinds.ALL.get(h).blood();
        }
        y = line(g, thirst ? "Sede: o corpo pede água outra vez." : "Sede: nenhuma. O corpo não pede água.", !thirst, thirst, i++, x, y, w);
        return line(g, blood ? "Sangue: corre em você, e você pode ser mordido." : "Sangue: nenhum. Ninguém tem o que morder.", !blood, blood, i, x, y, w);
    }

    /** One heart: its nature, what it gives and what it takes. */
    private int heart(GuiGraphics g, ItemStack icon, String name, String nature, int tone, String mark, String gift, String curse, int x, int y, int w) {
        List<FormattedCharSequence> gives = font.split(Component.literal(gift), w - 52), takes = font.split(Component.literal(curse), w - 52);
        int h = 32 + (gives.size() + takes.size()) * 10;
        g.fillGradient(x, y, x + w, y + h, alpha(mix(tone, 0x0C0A0F, 0.76f), 0.9f), alpha(0x0C0A0F, 0.7f));
        g.fill(x, y, x + 2, y + h, 0xFF000000 | tone);
        float beat = Math.max(0f, Mth.sin(Util.getMillis() / 260f)), size = 1.7f + 0.12f * beat * beat;
        g.pose().pushPose();
        g.pose().translate(x + 23 - 8 * size, y + h / 2f - 8 * size, 0);
        g.pose().scale(size, size, 0.01f);
        g.renderItem(icon, 0, 0);
        g.pose().popPose();
        int tx = x + 44, ty = y + 5;
        g.drawString(font, name, tx, ty, 0xFFFFFFFF, false);
        String chip = nature + (mark.isEmpty() ? "" : " · " + mark);
        boolean beside = font.width(name) + font.width(chip) + 14 < w - 44;
        if (beside) g.drawString(font, chip, x + w - 6 - font.width(chip), ty, 0xFF000000 | mix(tone, 0xFFFFFF, 0.3f), false);
        ty += 13;
        for (FormattedCharSequence l : gives) { g.drawString(font, l, tx, ty, 0xFF000000 | mix(GOOD, 0xFFFFFF, 0.35f), false); ty += 10; }
        ty += 3;
        for (FormattedCharSequence l : takes) { g.drawString(font, l, tx, ty, 0xFF000000 | mix(BAD, 0xFFFFFF, 0.35f), false); ty += 10; }
        return y + h + 4;
    }

    private static Item item(String heart) {
        return net.minecraft.core.registries.BuiltInRegistries.ITEM.get(net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("comamigos_balance", heart + "_heart"));
    }

    private static String taken(String heart, String what) {
        return item(heart).getDescription().getString() + ": " + said(heart + "." + what);
    }

    private static String said(String key) { return Component.translatable("comamigos_balance.taken." + key).getString(); }

    private int gives(GuiGraphics g, int x, int y, int w) {
        Stage s = stage();
        int i = 0;
        List<String> hearts = beating();
        if (!hearts.isEmpty()) {
            y = heading(g, "O que bate no seu peito", x, y, w, GOOD);
            for (String h : hearts) y = line(g, taken(h, "gift"), true, true, i++, x, y, w);
            for (String c : TakenHearts.chords(hearts)) y = line(g, "Acorde, " + said("chord." + c) + ": " + said("chord." + c + ".does"), true, true, i++, x, y, w);
            y += 5;
        }
        y = heading(g, stage == 0 ? "O que nasce com você" : stage == LAST ? "Enquanto dura" : "O que desperta nesta forma", x, y, w, GOOD);
        for (String t : s.gives) y = line(g, t, true, true, i++, x, y, w);
        if (!s.kept.isEmpty()) {
            y = heading(g, "O que continua seu", x, y + 5, w, mix(GOOD, 0x808080, 0.5f));
            for (String t : s.kept) y = line(g, t, true, false, i++, x, y, w);
        }
        return y;
    }

    private int weighs(GuiGraphics g, int x, int y, int w) {
        Stage s = stage();
        int i = 0;
        List<String> hearts = beating();
        if (!hearts.isEmpty()) {
            y = heading(g, "O que os corações cobram", x, y, w, BAD);
            for (String h : hearts) y = line(g, taken(h, "curse"), false, true, i++, x, y, w);
            y += 5;
        }
        y = heading(g, stage == 0 ? "O que pesa desde o berço" : stage == LAST ? "O preço" : "O que passa a pesar nesta forma", x, y, w, BAD);
        if (s.weighs.isEmpty()) y = wrap(g, "Nenhum fardo novo.", x, y, w, SOFT) + 3;
        for (String t : s.weighs) y = line(g, t, false, true, i++, x, y, w);
        if (s.lifted != null) {
            y = heading(g, "O que deixa de pesar", x, y + 5, w, GOOD);
            y = line(g, s.lifted, true, true, i++, x, y, w);
        }
        if (!s.carried.isEmpty()) {
            y = heading(g, "O que você ainda carrega", x, y + 5, w, mix(BAD, 0x808080, 0.5f));
            for (String t : s.carried) y = line(g, t, false, false, i++, x, y, w);
        }
        return y;
    }

    /** How one evolves, step by step, and what each of the next forms asks for. */
    private int way(GuiGraphics g, int x, int y, int w) {
        List<String[]> how = race().how;
        for (int i = 0; i < how.size(); i++) {
            int sx = x + slide(i), top = y;
            List<FormattedCharSequence> lines = font.split(Component.literal(how.get(i)[1]), w - 30);
            int h = 14 + lines.size() * 10;
            if (i < how.size() - 1) g.fill(sx + 9, top + 18, sx + 10, top + h + 6, alpha(race().colour, 0.4f));
            diamond(g, sx + 9, top + 8, 9, 0xFF000000 | mix(race().colour, 0x0C0A0F, 0.35f));
            diamond(g, sx + 9, top + 8, 7, 0xFF000000 | mix(race().colour, 0x0C0A0F, 0.8f));
            words(g, String.valueOf(i + 1), sx + 10, top + 5, 1f, 0xFFFFFFFF, true);
            g.drawString(font, how.get(i)[0], sx + 26, top, bright(), false);
            int ty = top + 11;
            for (FormattedCharSequence l : lines) { g.drawString(font, l, sx + 26, ty, TEXT, false); ty += 10; }
            y = top + h + 6;
        }
        y = heading(g, "As próximas formas", x, y + 2, w, race().colour);
        for (int f = 1; f <= reach(race); f++) {
            Stage s = race().stages.get(f);
            boolean is = lived(f);
            diamond(g, x + 4, y + 4, 3, is ? bright() : 0xFF4A454F);
            g.drawString(font, s.name, x + 13, y, is ? SOFT : TEXT, false);
            String need = is ? "já é sua" : trial(s) ? "uma prova" : s.need + " lembranças, " + s.kinds + " naturezas, " + (s.dawns == 1 ? "1 amanhecer" : s.dawns + " amanheceres") + " cada";
            g.drawString(font, need, x + w - font.width(need), y, is ? bright() : SOFT, false);
            y += 13;
        }
        return y;
    }

    // ---- the gifts of the race, as NeoOrigins knows them
    private static boolean gifted() { return ModList.get().isLoaded("neoorigins"); }

    private int gifts(GuiGraphics g, int x, int y, int w) {
        if (gifts == null) gifts = gifted() ? LineageGifts.of(race) : List.of();
        if (gifts.isEmpty()) return wrap(g, "Os dons desta linhagem ainda dormem.", x, y, w, SOFT);
        y = wrap(g, "Tudo o que o seu sangue já sabe fazer, e com que gesto chamar.", x, y, w, FAINT) + 4;
        return gifts(g, gifts, x, y, w);
    }

    // ---- hands
    @Override
    public boolean mouseClicked(double x, double y, int button) {
        for (int i = hits.size() - 1; i >= 0; i--) if (hits.get(i).in(x, y)) { hits.get(i).act().run(); return true; }
        turning = x < panelX();
        return true;
    }

    @Override
    public boolean mouseReleased(double x, double y, int button) {
        turning = false;
        return true;
    }

    @Override
    public boolean mouseDragged(double x, double y, int button, double dx, double dy) {
        if (!turning) return false;
        touched = true;
        yaw -= (float) dx * 1.6f;
        return true;
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sideways, double up) {
        if (x < panelX()) go(stage - (int) Math.signum(up));
        else scroll = Mth.clamp(scroll - (float) up * 18f, 0, reach);
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        switch (key) {
            case GLFW.GLFW_KEY_LEFT -> go(stage - 1);
            case GLFW.GLFW_KEY_RIGHT -> go(stage + 1);
            case GLFW.GLFW_KEY_DOWN -> scroll = Mth.clamp(scroll + 18, 0, reach);
            case GLFW.GLFW_KEY_UP -> scroll = Mth.clamp(scroll - 18, 0, reach);
            case GLFW.GLFW_KEY_TAB -> show(tabs().get((tabs().indexOf(tab) + 1) % tabs().size()));
            default -> {
                for (KeyMapping k : minecraft.options.keyMappings)                     // the key that opened it closes it
                    if (k.getName().equals("key.neoorigins.view_info") && k.matches(key, scan)) { onClose(); return true; }
                return super.keyPressed(key, scan, mods);
            }
        }
        return true;
    }
}
