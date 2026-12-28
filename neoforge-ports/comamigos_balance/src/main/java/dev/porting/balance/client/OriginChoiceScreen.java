package dev.porting.balance.client;

import com.cyberday1.neoorigins.api.origin.Origin;
import com.cyberday1.neoorigins.api.origin.OriginLayer;
import com.cyberday1.neoorigins.client.ClientOriginState;
import com.cyberday1.neoorigins.data.OriginDataManager;
import com.cyberday1.neoorigins.screen.OriginSelectionPresenter;
import com.cyberday1.neoorigins.screen.OriginSelectionScreen;
import com.cyberday1.neoorigins.screen.PickerScreen;
import com.cyberday1.neoorigins.screen.model.OriginDetailViewModel;
import com.cyberday1.neoorigins.screen.model.OriginListEntry;
import com.mojang.logging.LogUtils;
import dev.porting.balance.mixin.OriginSelectionAccessor;
import java.util.List;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import org.lwjgl.glfw.GLFW;

/**
 * The first choice (blood, craft, past) in the look of LineageScreen, in place of the picker of NeoOrigins. Only the look
 * is ours: rows, claims, order of the steps and what is sent to the server come from the presenter of the original
 * screen, which is kept, never shown, and asked to close as it always did (it tells the server about an unfinished
 * choice). If anything here fails, the original screen takes its place. Only touched with NeoOrigins installed.
 */
final class OriginChoiceScreen extends LoreScreen implements PickerScreen {
    private static final int BOTTOM = 34, ROW = 18;
    private static final ResourceLocation BLOOD = ResourceLocation.parse("neoorigins:origin");
    /** What a name or an id says about its light; the first that fits wins. */
    private static final Object[][] LIGHTS = {
            {0x5AA9E0, "merling", "abyssal", "siren", "kraken", "water", "fisher", "sailor", "angler", "pirate"}, {0xE8703A, "blaz", "cinder", "fire", "strider", "cook", "smith"},
            {0x9FD8E8, "frost", "breeze", "air_", "wind", "avian", "elytrian", "acrobat", "scout"}, {0x7FB24E, "sylvan", "verdant", "spore", "farm", "herbal", "wood", "lumber", "witch", "hunter", "rancher", "beast", "tamer"},
            {0x7C6AD8, "ender", "void", "umbral", "gravity", "darkness", "phantom", "mage", "wraith", "haunted", "cultist", "alchem", "disench"}, {0xA33A32, "vampire", "asura", "berserk", "butcher", "warrior", "soldier"},
            {0x3E9C98, "sculk", "warden", "gorgon", "slime", "crypt"}, {0xE0B65A, "piglin", "golden", "hive", "feline", "cleric", "acolyte", "paladin", "merchant", "trader", "scribe"},
            {0xA8947C, "golem", "cave", "stone", "dwarf", "earth", "automaton", "iron", "mason", "miner", "titan", "guard", "sent", "deep"}};
    private static boolean plain;                                                      // the next picker is the original one

    private final OriginSelectionScreen original;
    private final OriginSelectionPresenter choice;
    private boolean ready;
    private EditBox search;
    private float listAt, listReach, scroll, reach;
    private ResourceLocation blood, shown;                                             // the race taken in the step before; what the page is about
    private Origin origin;
    private String about = "";
    private List<LineageGifts.Gift> gifts = List.of();
    private int race = -1;
    private LineageGallery.Portrait portrait;

    /** The picker that is about to open, in our look; the same one when it is not the usual picker or ours failed. */
    static Screen instead(Screen opening) {
        if (opening == null || opening.getClass() != OriginSelectionScreen.class) return opening;
        if (plain) {
            plain = false;
            return opening;
        }
        try {
            return new OriginChoiceScreen((OriginSelectionScreen) opening);
        } catch (RuntimeException | LinkageError ex) {
            LogUtils.getLogger().warn("Our origin choice cannot open, the original stays", ex);
            return opening;
        }
    }

    private OriginChoiceScreen(OriginSelectionScreen original) {
        super(original.getTitle());
        this.original = original;
        OriginSelectionAccessor in = (OriginSelectionAccessor) original;
        choice = in.hf$presenter();
        choice.setScopedLayers(in.hf$scopedLayers());
        choice.setForceReselect(in.hf$forceReselect());
        choice.setSortMode(OriginSelectionPresenter.SortMode.NAME_ASC);
        blood = ClientOriginState.getOrigin(BLOOD);
    }

    @Override
    protected void init() {
        String was = search == null ? "" : search.getValue();
        search = new EditBox(font, 18, TOP + 27, listW() - 22, 10, Component.literal("Procurar"));
        search.setBordered(false);
        search.setMaxLength(32);
        search.setTextColor(TEXT & 0xFFFFFF);
        search.setValue(was);
        search.setResponder(s -> listAt = 0);
        setFocused(search);
        search.setFocused(true);
        if (ready) return;                                                             // the window changed size: the choice goes on
        ready = true;
        if (!choice.init()) {
            onClose();
            return;
        }
        choice.buildRows();
        look();
    }

    // ---- state
    private int listW() { return Mth.clamp((int) (width * 0.25f), 104, 170); }

    private int panelX() { return (int) (width * 0.57f); }

    /** "caido" finds "Coração Caído": accents and capitals do not matter. */
    private List<OriginListEntry> rows() {
        String asked = OriginPanelStyle.norm(search.getValue().trim());
        return choice.filteredRows().stream().filter(e -> !e.isSectionHeader() && OriginPanelStyle.norm(e.displayName()).contains(asked)).toList();
    }

    private boolean atBlood() {
        OriginLayer l = choice.currentLayer();
        return l != null && l.id().equals(BLOOD);
    }

    /** Reads everything the page says about what is chosen now; in the later steps the body is still that of the blood. */
    private void look() {
        shown = choice.selectedOriginId();
        OriginDetailViewModel vm = shown == null ? null : OriginDetailViewModel.compute(shown, true);
        origin = vm == null ? null : vm.origin();
        about = origin == null || origin.description() == null ? "" : origin.description().getString();
        gifts = shown == null ? List.of() : LineageGifts.of(shown.toString());
        int r = LineageGifts.lineage(atBlood() ? shown : blood);
        if (r != race) portrait = r < 0 || LineageScreen.book().size() <= r ? null : LineageGallery.portrait(r, 0);
        race = r;
        scroll = 0;
        repaint();
    }

    private void pick(ResourceLocation id) {
        if (id == null || id.equals(choice.selectedOriginId())) return;
        choice.select(id);
        click(1.2f);
        look();
        List<OriginListEntry> rows = rows();                                           // chosen by chance or by key: bring it into sight
        for (int i = 0; i < rows.size(); i++) if (rows.get(i).id().equals(id)) {
            int room = height - BOTTOM - listTop() - 4;
            listAt = Mth.clamp(listAt, (i + 1) * ROW - room, i * ROW);
        }
    }

    private void step(int by) {
        List<OriginListEntry> rows = rows();
        if (rows.isEmpty()) return;
        int at = -1;
        for (int i = 0; i < rows.size(); i++) if (rows.get(i).id().equals(choice.selectedOriginId())) at = i;
        pick(rows.get(Mth.clamp(at < 0 ? 0 : at + by, 0, rows.size() - 1)).id());
    }

    private void confirm() {
        if (choice.selectedOriginId() == null || !choice.canConfirm()) return;
        if (atBlood()) blood = choice.selectedOriginId();
        minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.AMETHYST_BLOCK_CHIME, 0.8f, 0.8f));
        if (choice.confirm()) next();
        else onClose();
    }

    private void back() {
        if (choice.back()) next();
        click(0.8f);
    }

    private void next() {
        search.setValue("");
        choice.buildRows();
        listAt = 0;
        look();
    }

    private void chance() {
        ResourceLocation id = choice.randomId();
        for (int i = 0; i < 30 && id != null && choice.claimedBy(id) != null; i++) id = choice.randomId();
        if (id != null && choice.claimedBy(id) == null) pick(id);
    }

    private void click(float pitch) { minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.AMETHYST_BLOCK_HIT, pitch, 0.5f)); }

    /** The server said who owns what: rows and the button read it anew in every frame. */
    @Override
    public void onClaimsChanged() {}

    @Override
    public boolean shouldCloseOnEsc() { return original.shouldCloseOnEsc(); }

    @Override
    public void onClose() { original.onClose(); }

    @Override
    public void tick() {
        if (portrait != null) portrait.tick();
    }

    // ---- drawing
    private int light(ResourceLocation id) {
        int r = LineageGifts.lineage(id);
        if (r >= 0 && r < LineageScreen.book().size()) return LineageScreen.book().get(r).colour();
        if (id != null) for (Object[] l : LIGHTS) for (int i = 1; i < l.length; i++) if (id.getPath().contains((String) l[i])) return (int) l[0];
        return 0xB9A27C;
    }

    private int light() { return light(shown != null ? shown : blood); }

    private static int bright(int c) { return 0xFF000000 | mix(c, 0xFFFFFF, 0.35f); }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partial) { backdrop(g, light(), listW(), panelX(), height - BOTTOM); }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partial) {
        if (choice.currentLayer() == null) return;
        mx = mouseX;
        my = mouseY;
        hits.clear();
        int depth = 0;
        try {
            renderBackground(g, mouseX, mouseY, partial);
            body(g);
            g.pose().pushPose();
            depth++;
            g.pose().translate(0, 0, 400);
            top(g);
            list(g);
            panel(g);
            steps(g);
            search.render(g, mouseX, mouseY, partial);
            g.pose().popPose();
            depth--;
            curtain(g);
        } catch (RuntimeException | LinkageError ex) {                                 // nobody may be kept out of the world by a picture
            LogUtils.getLogger().error("Our origin choice failed, the original takes its place", ex);
            if (depth > 0) g.pose().popPose();
            plain = true;
            minecraft.tell(() -> minecraft.setScreen(original));
        }
    }

    private void top(GuiGraphics g) {
        g.fillGradient(0, 0, width, TOP, 0xB0000000, 0x40000000);
        g.fill(0, TOP - 1, width, TOP, alpha(light(), 0.45f));
        String at = choice.currentLayer().id().getPath(), title = atBlood() ? "De que sangue você vem?" : at.equals("class") ? "Que ofício as suas mãos conhecem?"
                : at.equals("background") ? "O que ficou para trás?" : choice.currentLayer().name().getString();
        words(g, title, 10, 6, 1.4f, bright(light()), false);
        if (choice.totalLayers() > 1) {
            String s = "Pergunta " + (choice.currentLayerIndex() + 1) + " de " + choice.totalLayers();
            g.drawString(font, s, width - 10 - font.width(s), 9, SOFT, true);
        }
    }

    private int listTop() { return TOP + 44; }

    private void list(GuiGraphics g) {
        int w = listW(), y0 = listTop(), foot = height - BOTTOM - 4, c = light();
        g.fillGradient(0, TOP, w, height - BOTTOM, 0x50000000, 0x70000000);
        g.fill(w, TOP, w + 1, height - BOTTOM, 0x20FFFFFF);
        frame(g, 8, TOP + 21, w - 14, 18, 0x30000000, search.isFocused() ? alpha(c, 0.6f) : 0x30FFFFFF);
        g.drawString(font, "Procure pelo nome", 10, TOP + 8, FAINT, false);
        List<OriginListEntry> rows = rows();
        if (rows.isEmpty()) wrap(g, "Ninguém atende por esse nome.", 12, y0 + 4, w - 20, FAINT);
        int room = foot - y0;
        listReach = Math.max(0, rows.size() * ROW - room);
        listAt = Mth.clamp(listAt, 0, listReach);
        g.enableScissor(0, y0, w, foot);
        for (int i = 0; i < rows.size(); i++) {
            int y = y0 + i * ROW - Math.round(listAt);
            if (y + ROW < y0 || y > foot) continue;
            OriginListEntry e = rows.get(i);
            Hit h = new Hit(6, Math.max(y, y0), w - 12, Math.min(y + ROW, foot) - Math.max(y, y0), () -> pick(e.id()));
            hits.add(h);
            boolean on = e.id().equals(choice.selectedOriginId()), over = h.in(mx, my);
            String owner = choice.claimedBy(e.id());
            int tone = light(e.id());
            if (on) {
                g.fill(6, y, w - 8, y + ROW - 1, alpha(tone, 0.26f));
                g.fill(6, y, 8, y + ROW - 1, 0xFF000000 | tone);
            } else if (over) g.fill(6, y, w - 8, y + ROW - 1, 0x16FFFFFF);
            Origin o = OriginDataManager.INSTANCE.getOrigin(e.id());
            if (o != null) g.renderItem(o.icon(), 11, y);
            float size = Math.min(1f, (w - 42) / (float) Math.max(1, font.width(e.displayName())));
            words(g, e.displayName(), 31, y + (owner == null ? 4 : 1), size, owner != null ? FAINT : on ? 0xFFFFFFFF : over ? TEXT : SOFT, false);
            if (owner != null) words(g, "já é de " + owner, 31, y + 10, Math.min(0.75f, (w - 42) / (float) Math.max(1, font.width("já é de " + owner))), 0xFFB08A5A, false);
        }
        g.disableScissor();
        bar(g, w - 5, y0, foot, listAt, listReach, bright(c));
    }

    private static void bar(GuiGraphics g, int x, int top, int foot, float at, float reach, int colour) {
        if (reach <= 0) return;
        int room = foot - top, tall = Math.max(12, (int) (room * room / (room + reach))), y = top + (int) ((room - tall) * at / reach);
        g.fill(x, top, x + 2, foot, 0x30FFFFFF);
        g.fill(x, y, x + 2, y + tall, colour);
    }

    private void body(GuiGraphics g) {
        int left = listW() + 1, right = panelX(), w = right - left, cx = left + w / 2, foot = height - BOTTOM, floor = foot - 20, tall = floor - TOP - 8;
        pedestal(g, cx, floor, w, light());
        idle();
        if (portrait != null && !portrait.ready()) {
            words(g, "...", cx, height / 2f, 1f, FAINT, true);
            return;
        }
        LineageGallery.Portrait p = portrait;
        g.enableScissor(left, TOP, right, foot);
        paint(g, left, right, foot, p == null ? this : p, () -> {
            if (p != null) p.draw(g, cx, floor, w - 8, tall, yaw, true, false);
            else LineageGallery.body(g, cx, floor, Math.min(tall / 2.4f, w / 1.6f), yaw, true, -1, 0, 0, null);
        });
        g.disableScissor();
    }

    private void panel(GuiGraphics g) {
        int x = panelX() + 6, w = width - x - 12, y = TOP + 8, foot = height - BOTTOM - 4, c = light();
        if (origin == null) {
            y = wrap(g, "Olhe com calma. Cada escolha dá e cobra, e o que for dito aqui caminha com você.", x, y, w, SOFT);
            wrap(g, "Os nomes estão à esquerda; toque num deles para ouvir a sua história.", x, y + 6, w, FAINT);
            return;
        }
        String name = origin.name().getString(), owner = choice.claimedBy(shown), chip = owner == null ? null : "Já é de " + owner;
        int cw = chip == null ? 0 : font.width(chip) + 10;
        words(g, name, x, y, Mth.clamp((w - cw - 6) / (float) Math.max(1, font.width(name)), 0.6f, 1.6f), 0xFFFFFFFF, false);
        if (chip != null) {
            frame(g, x + w - cw, y, cw, 13, alpha(BAD, 0.14f), alpha(BAD, 0.7f));
            g.drawString(font, chip, x + w - cw + 5, y + 3, 0xFF000000 | BAD, false);
        }
        y += 17;
        int dots = origin.impact() == null ? 0 : origin.impact().getDotCount();
        String weight = "O quanto muda você";
        g.drawString(font, weight, x, y, bright(c), true);
        for (int i = 0; i < 3; i++) diamond(g, x + font.width(weight) + 11 + i * 11, y + 3, 3, i < dots ? 0xFF000000 | c : 0xFF3A363F);
        y += 13;
        g.fill(x, y, x + w, y + 1, 0x28FFFFFF);
        y += 2;
        g.enableScissor(x - 4, y, x + w + 6, foot);
        int from = y + 4 - Math.round(scroll), inner = w - 6, end = wrap(g, about, x, from, inner, TEXT) + 6;
        int r = LineageGifts.lineage(shown);
        if (r >= 0 && r < LineageScreen.book().size()) end = forms(g, LineageScreen.book().get(r), x, end, inner, c);
        end = gifts(g, gifts, x, end, inner);
        g.disableScissor();
        reach = Math.max(0, end - from + 8 - (foot - y));
        scroll = Mth.clamp(scroll, 0, reach);
        bar(g, x + w + 2, y, foot, scroll, reach, bright(c));
    }

    /** The five lineages grow: the first names of the way, and that there is more after them. */
    private int forms(GuiGraphics g, LineageScreen.Race of, int x, int y, int w, int c) {
        g.drawString(font, "O que este sangue pode vir a ser", x, y, bright(c), false);
        y += 13;
        for (int i = 0; i <= LineageScreen.APEX; i++) {
            diamond(g, x + 4, y + 4, 3, i == 0 ? 0xFF000000 | c : 0xFF000000 | mix(c, 0x16141A, 0.55f));
            g.drawString(font, of.stages().get(i).name(), x + 13, y, i == 0 ? TEXT : SOFT, false);
            y += 12;
        }
        return wrap(g, "Depois delas, outras formas ainda dormem.", x + 13, y, w - 13, FAINT) + 8;
    }

    private void steps(GuiGraphics g) {
        int y0 = height - BOTTOM, c = light(), y = y0 + 9;
        g.fillGradient(0, y0, width, height, 0x60000000, 0xC0000000);
        g.fill(0, y0, width, y0 + 1, alpha(c, 0.45f));
        int n = choice.totalLayers(), at = choice.currentLayerIndex(), mid = width / 2;
        if (n > 1) for (int i = 0; i < n; i++) {
            int x = mid + (int) ((i - (n - 1) / 2f) * 34);
            if (i > 0) g.fill(x - 27, y + 7, x - 7, y + 8, 0xFF000000 | (i <= at ? c : mix(c, 0x16141A, 0.75f)));
            if (i == at) diamond(g, x, y + 7, 9, alpha(c, 0.35f + 0.2f * Mth.sin(Util.getMillis() / 380f)));
            diamond(g, x, y + 7, 6, i == at ? 0xFFFFFFFF : 0xFF000000 | mix(c, 0x16141A, 0.4f));
            diamond(g, x, y + 7, 5, i <= at ? 0xFF000000 | c : 0xFF0D0B10);
        }
        if (at > 0) button(g, "Voltar", 10, y, true, false, this::back);
        String go = at + 1 < n ? "É daqui que venho" : "Assim começo";
        if (!atBlood()) go = at + 1 < n ? "É isto que sei" : "Assim começo";
        boolean can = choice.selectedOriginId() != null && choice.canConfirm();
        int x = width - 10 - font.width(go) - 16;
        button(g, go, x, y, can, true, this::confirm);
        if (choice.currentLayer().allowRandom()) button(g, "Ao acaso", x - 8 - font.width("Ao acaso") - 16, y, true, false, this::chance);
    }

    private void button(GuiGraphics g, String text, int x, int y, boolean live, boolean main, Runnable act) {
        Hit h = new Hit(x, y, font.width(text) + 16, 16, act);
        if (live) hits.add(h);
        boolean over = live && h.in(mx, my);
        int c = light();
        frame(g, x, y, h.w(), 16, !live ? 0x10FFFFFF : main ? alpha(c, over ? 0.6f : 0.38f) : over ? 0x30FFFFFF : 0x18FFFFFF, !live ? 0x20FFFFFF : main ? bright(c) : 0x40FFFFFF);
        g.drawString(font, text, x + 8, y + 4, !live ? FAINT : main || over ? 0xFFFFFFFF : SOFT, false);
    }

    // ---- hands
    @Override
    public boolean mouseClicked(double x, double y, int button) {
        for (int i = hits.size() - 1; i >= 0; i--) if (hits.get(i).in(x, y)) { hits.get(i).act().run(); return true; }
        turning = x > listW() && x < panelX() && y > TOP && y < height - BOTTOM;
        if (!turning) search.mouseClicked(x, y, button);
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
        if (x < panelX()) listAt = Mth.clamp(listAt - (float) up * ROW * 2, 0, listReach);
        else scroll = Mth.clamp(scroll - (float) up * 18f, 0, reach);
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        switch (key) {
            case GLFW.GLFW_KEY_DOWN -> step(1);
            case GLFW.GLFW_KEY_UP -> step(-1);
            case GLFW.GLFW_KEY_PAGE_DOWN -> scroll = Mth.clamp(scroll + 60, 0, reach);
            case GLFW.GLFW_KEY_PAGE_UP -> scroll = Mth.clamp(scroll - 60, 0, reach);
            case GLFW.GLFW_KEY_TAB -> { }
            case GLFW.GLFW_KEY_ESCAPE -> { return super.keyPressed(key, scan, mods); }
            default -> { return search.keyPressed(key, scan, mods); }
        }
        return true;
    }

    @Override
    public boolean charTyped(char c, int mods) { return search.charTyped(c, mods); }
}
