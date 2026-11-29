package dev.porting.balance.mixin;

import com.cyberday1.neoorigins.client.theme.UITheme;
import com.cyberday1.neoorigins.client.theme.UIThemeUtils;
import com.cyberday1.neoorigins.screen.detail.OriginDetailPanel;
import com.cyberday1.neoorigins.screen.model.OriginDetailViewModel;
import java.lang.reflect.Method;
import java.text.Normalizer;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Heartforge restyle of the NeoOrigins origin details (the panel next to the origin list):
 *  - powers as cards in two columns, each with a themed item icon, bold name, wrapped description and the key badge
 *    of active powers;
 *  - the evolution path as one column per stage (Evoluído / Ascendido / Ápice) with the kills needed, a check when
 *    reached, gains in green and losses struck through in red, and a kill progress bar on top.
 * Only the drawing changes: the data (view model, evolution tiers) is NeoOrigins' own. Optional mixin config
 * (required: false), so a NeoOrigins update that moves things around just brings the original panel back.
 */
@Mixin(value = OriginDetailPanel.class, remap = false)
public abstract class OriginDetailPanelMixin {
    @Shadow @Final private Font font;
    @Shadow private int x;
    @Shadow private int textW;
    @Shadow private OriginDetailViewModel vm;
    @Shadow private List<FormattedCharSequence> descLines;
    @Shadow private OriginDetailPanel.EvolutionProgress progress;

    @Shadow
    private List<?> computeEvoTiers(int width) {
        throw new AssertionError();
    }

    @Unique private static final int HF_PAD = 10;
    /** The parchment font (Newsreader) is taller than the vanilla 9 px line: give every line room. */
    @Unique private static final int HF_LH = 12, HF_NAME_H = 14, HF_TOP = 6;
    @Unique private static final Map<String, Method> HF_ACCESSORS = new HashMap<>();

    @Inject(method = "renderPowers", at = @At("HEAD"), cancellable = true)
    private void hf$renderPowers(GuiGraphics g, UITheme theme, int y, CallbackInfoReturnable<Integer> cir) {
        cir.setReturnValue(hf$powers(g, theme, y));
    }

    @Inject(method = "renderEvolution", at = @At("HEAD"), cancellable = true)
    private void hf$renderEvolution(GuiGraphics g, UITheme theme, int y, CallbackInfo ci) {
        hf$evolution(g, theme, y);
        ci.cancel();
    }

    @Inject(method = "computeContentHeight", at = @At("HEAD"), cancellable = true)
    private void hf$contentHeight(CallbackInfoReturnable<Integer> cir) {
        int h = 8 + (descLines == null ? 0 : descLines.size()) * 10 + 8;
        if (vm != null && vm.origin() != null && vm.origin().spawnLocation().isPresent()
                && !vm.origin().spawnLocation().get().formatSummary().isEmpty()) h += 10;
        UITheme theme = UITheme.current();
        int afterPowers = hf$powers(null, theme, 0);
        h += hf$evolution(null, theme, afterPowers);
        cir.setReturnValue(h);
    }

    // ------------------------------------------------------------------ colours
    @Unique
    private static int hf$alpha(int rgb, int a) {
        return (a << 24) | (rgb & 0xFFFFFF);
    }

    @Unique
    private static int hf$cardFill(UITheme t) {
        return t.flat() ? 0x26FFFFFF : 0x1C5A3A1A;
    }

    @Unique
    private static int hf$good(UITheme t) {
        return t.flat() ? 0xFF7CE07C : 0xFF2F6E2A;
    }

    @Unique
    private static int hf$bad(UITheme t) {
        return t.flat() ? 0xFFFF7A70 : 0xFF8E2A22;
    }

    @Unique
    private void hf$card(GuiGraphics g, UITheme t, int x0, int y0, int x1, int y1, int accent) {
        g.fill(x0, y0, x1, y1, hf$cardFill(t));
        int b = hf$alpha(t.borderColor(), 0x70);
        g.fill(x0, y0, x1, y0 + 1, b);
        g.fill(x0, y1 - 1, x1, y1, b);
        g.fill(x0, y0, x0 + 1, y1, b);
        g.fill(x1 - 1, y0, x1, y1, b);
        g.fill(x0, y0, x0 + 2, y1, accent);              // accent bar on the left
    }

    /** Section title with a rule running to the right edge. */
    @Unique
    private int hf$header(GuiGraphics g, UITheme t, Component title, int y, String right) {
        return hf$header(g, t, HF_PAD, title, y, right, t.headerColor());
    }

    @Unique
    private int hf$header(GuiGraphics g, UITheme t, int indent, Component title, int y, String right, int titleColor) {
        int left = x + indent, edge = x + HF_PAD + textW;
        Component c = UIThemeUtils.themedBold(title);
        if (g != null) {
            g.drawString(font, c, left, y, titleColor, false);
            int tx = left + font.width(c) + 6;
            int rx = edge;
            if (right != null) {
                Component r = UIThemeUtils.themed(Component.literal(right));
                rx = edge - font.width(r);
                g.drawString(font, r, rx, y, t.mutedColor(), false);
                rx -= 6;
            }
            if (rx > tx) g.fill(tx, y + 4, rx, y + 5, hf$alpha(t.borderColor(), 0x90));
        }
        return y + 14;
    }

    // ------------------------------------------------------------------ powers
    /** Powers grouped as active abilities, attributes, passives, weaknesses and resources (see OriginPanelStyle). */
    @Unique
    private int hf$powers(GuiGraphics g, UITheme t, int y) {
        List<dev.porting.balance.client.OriginPanelStyle.Entry> all = dev.porting.balance.client.OriginPanelStyle.entries(vm);
        if (all.isEmpty()) return y;
        for (dev.porting.balance.client.OriginPanelStyle.Kind kind : dev.porting.balance.client.OriginPanelStyle.Kind.values()) {
            List<dev.porting.balance.client.OriginPanelStyle.Entry> group = new ArrayList<>();
            for (var e : all) if (e.kind() == kind) group.add(e);
            if (group.isEmpty()) continue;
            y += 4;
            int color = kind.color(t.flat());
            if (g != null) g.fill(x + HF_PAD, y + 1, x + HF_PAD + 3, y + 8, color);
            y = hf$header(g, t, HF_PAD + 6, Component.literal(kind.title), y, String.valueOf(group.size()), color);
            y = hf$cards(g, t, y, group, color);
        }
        return y + 2;
    }

    @Unique
    private int hf$cards(GuiGraphics g, UITheme t, int y, List<dev.porting.balance.client.OriginPanelStyle.Entry> group, int accent) {
        int left = x + HF_PAD, gap = 6;
        int cols = textW >= 300 ? 2 : 1;
        int colW = (textW - gap * (cols - 1)) / cols;
        int textX = 26, wrapW = colW - textX - 6;
        for (int row = 0; row * cols < group.size(); row++) {
            int rowH = 0;
            List<List<FormattedCharSequence>> wrapped = new ArrayList<>();
            for (int c = 0; c < cols && row * cols + c < group.size(); c++) {
                String d = group.get(row * cols + c).desc();
                List<FormattedCharSequence> lines = d.isEmpty() ? List.of()
                        : font.split(UIThemeUtils.themed(Component.literal(d)), Math.max(40, wrapW));
                wrapped.add(lines);
                rowH = Math.max(rowH, Math.max(30, HF_TOP + HF_NAME_H + lines.size() * HF_LH + 7));
            }
            if (g != null) {
                for (int c = 0; c < wrapped.size(); c++) {
                    var e = group.get(row * cols + c);
                    int cx = left + c * (colW + gap);
                    hf$card(g, t, cx, y, cx + colW, y + rowH, accent);
                    g.fill(cx + 5, y + 5, cx + 23, y + 23, t.flat() ? 0x30000000 : 0x225A3A1A);
                    g.renderItem(new ItemStack(e.icon()), cx + 6, y + 6);
                    int nameMax = colW - textX - 6;
                    if (!e.key().isEmpty()) {
                        Component k = Component.literal(e.key());
                        int kw = font.width(k);
                        int kx = cx + colW - kw - 6;
                        g.fill(kx - 3, y + 4, kx + kw + 3, y + 15, hf$alpha(accent, 0x45));
                        g.drawString(font, k, kx, y + 6, accent, false);
                        nameMax -= kw + 10;
                    }
                    Component n = UIThemeUtils.themedBold(Component.literal(e.name()));
                    g.drawString(font, font.split(n, Math.max(30, nameMax)).get(0), cx + textX, y + HF_TOP, t.powerNameColor(), false);
                    int ly = y + HF_TOP + HF_NAME_H;
                    for (FormattedCharSequence line : wrapped.get(c)) {
                        g.drawString(font, line, cx + textX, ly, t.powerDescriptionColor(), false);
                        ly += HF_LH;
                    }
                }
            }
            y += rowH + gap;
        }
        return y;
    }

    // ------------------------------------------------------------------ evolution
    @Unique
    private static Object hf$get(Object rec, String accessor) {
        try {
            String k = rec.getClass().getName() + "#" + accessor;
            Method m = HF_ACCESSORS.get(k);
            if (m == null) {
                m = rec.getClass().getDeclaredMethod(accessor);
                m.setAccessible(true);
                HF_ACCESSORS.put(k, m);
            }
            return m.invoke(rec);
        } catch (ReflectiveOperationException | RuntimeException e) {
            return null;
        }
    }

    @Unique
    private static String hf$tierName(int tier) {
        return switch (tier) {
            case 1 -> "Evoluído";
            case 2 -> "Ascendido";
            case 3 -> "Ápice";
            default -> "Estágio " + tier;
        };
    }

    /** Layout of one evolution stage column: first entry {height, header height}, then {text, x (-1 = right), y, colour}. */
    @Unique
    private List<Object[]> hf$stage(UITheme t, Object tier, int colW, boolean prog, int cur) {
        List<Object[]> out = new ArrayList<>();
        out.add(new Object[] {0, 0});
        int tn = (Integer) hf$get(tier, "tier");
        boolean reached = prog && tn <= cur;
        int inner = colW - 12;
        Component name = UIThemeUtils.themedBold(Component.literal(hf$tierName(tn)));
        String rightTxt = reached ? "✔" : (prog ? progress.killsForTier(tn) + " abates" : "");
        Component right = reached ? Component.literal(rightTxt) : UIThemeUtils.themed(Component.literal(rightTxt));   // the check mark is in the vanilla font
        int nameColor = reached ? t.accentColor() : t.powerNameColor();
        int rightColor = reached ? t.accentColor() : t.mutedColor();
        int y = 5;
        out.add(new Object[] {font.split(name, inner).get(0), 6, y, nameColor});
        if (!rightTxt.isEmpty()) {
            boolean fits = font.width(name) + font.width(right) + 14 <= colW;
            if (!fits) y += HF_NAME_H;
            out.add(new Object[] {right.getVisualOrderText(), -1, y, rightColor});
        }
        y += HF_NAME_H + 2;
        int headH = y;
        y += 2;
        List<?> added = (List<?>) hf$get(tier, "added");
        List<?> removed = (List<?>) hf$get(tier, "removed");
        if (added != null) for (Object line : added) {
            String nm = (String) hf$get(line, "name");
            for (FormattedCharSequence l : font.split(UIThemeUtils.themedBold(Component.literal("+ " + nm)), inner)) {
                out.add(new Object[] {l, 6, y, hf$good(t)});
                y += HF_NAME_H;
            }
            List<?> desc = (List<?>) hf$get(line, "desc");
            if (desc != null) for (Object d : desc) {
                out.add(new Object[] {(FormattedCharSequence) d, 14, y, t.powerDescriptionColor()});
                y += HF_LH;
            }
            y += 3;
        }
        if (removed != null) for (Object nm : removed) {
            Component rc = UIThemeUtils.themed(Component.literal("- " + nm).withStyle(Style.EMPTY.withStrikethrough(true)));
            for (FormattedCharSequence l : font.split(rc, inner)) {
                out.add(new Object[] {l, 6, y, hf$bad(t)});
                y += HF_NAME_H;
            }
        }
        out.get(0)[0] = y + 4;
        out.get(0)[1] = headH;
        return out;
    }

    /** Returns the y after the section (draws when g != null). */
    @Unique
    private int hf$evolution(GuiGraphics g, UITheme t, int y) {
        int left = x + HF_PAD, gap = 6;
        int cols = textW >= 3 * 165 + 2 * gap ? 3 : (textW >= 2 * 150 + gap ? 2 : 1);
        int colW = (textW - gap * (cols - 1)) / cols;
        List<?> tiers;
        try {
            tiers = computeEvoTiers(Math.max(40, colW - 20));
        } catch (RuntimeException e) {
            return y;
        }
        if (tiers == null || tiers.isEmpty()) return y;
        boolean prog = progress != null && progress.enabled();
        int cur = prog ? progress.currentTier() : 0;
        y += 4;
        y = hf$header(g, t, Component.translatable("gui.neoorigins.info.evolution_path"), y, null);
        if (prog) {
            int maxTier = 0;
            for (Object o : tiers) maxTier = Math.max(maxTier, (Integer) hf$get(o, "tier"));
            int kills = progress.currentKills();
            boolean apex = cur >= maxTier;
            int need = apex ? kills : progress.killsForTier(cur + 1);
            String label = apex ? "Ápice alcançado - " + kills + " abates" : "Abates: " + kills + " / " + need + " para " + hf$tierName(cur + 1);
            if (g != null) {
                g.drawString(font, UIThemeUtils.themed(Component.literal(label)), left, y, t.accentColor(), false);
                int by = y + 11, bw = textW;
                g.fill(left, by, left + bw, by + 4, hf$alpha(t.borderColor(), 0x50));
                float f = apex ? 1f : Mth.clamp(need <= 0 ? 0f : (float) kills / need, 0f, 1f);
                g.fill(left, by, left + Math.round(bw * f), by + 4, hf$alpha(t.accentColor(), 0xFF));
            }
            y += 20;
        }
        for (int start = 0; start < tiers.size(); start += cols) {
            int rowH = 0;
            List<List<Object[]>> layouts = new ArrayList<>();
            for (int c = 0; c < cols && start + c < tiers.size(); c++) {
                List<Object[]> lay = hf$stage(t, tiers.get(start + c), colW, prog, cur);
                layouts.add(lay);
                rowH = Math.max(rowH, (Integer) lay.get(0)[0]);
            }
            if (g != null) {
                for (int c = 0; c < layouts.size(); c++) {
                    Object tier = tiers.get(start + c);
                    int tn = (Integer) hf$get(tier, "tier");
                    boolean reached = prog && tn <= cur;
                    int cx = left + c * (colW + gap), cy = y;
                    List<Object[]> lay = layouts.get(c);
                    int headH = (Integer) lay.get(0)[1];
                    int accent = reached ? hf$alpha(t.accentColor(), 0xFF) : hf$alpha(t.mutedColor(), 0xC0);
                    hf$card(g, t, cx, cy, cx + colW, cy + rowH, accent);
                    g.fill(cx + 2, cy + 1, cx + colW - 1, cy + headH - 1, reached ? hf$alpha(t.accentColor(), 0x38) : hf$alpha(t.borderColor(), 0x22));
                    for (int i = 1; i < lay.size(); i++) {
                        Object[] ln = lay.get(i);
                        int lx = (Integer) ln[1] < 0 ? cx + colW - 5 - font.width((FormattedCharSequence) ln[0]) : cx + (Integer) ln[1];
                        g.drawString(font, (FormattedCharSequence) ln[0], lx, cy + (Integer) ln[2], (Integer) ln[3], false);
                    }
                }
            }
            y += rowH + gap;
        }
        return y;
    }

    /** "Spawns in: Overworld — Ocean biomes" comes straight from NeoOrigins in English: say it in Portuguese. */
    @org.spongepowered.asm.mixin.injection.Redirect(method = "renderBody", at = @At(value = "INVOKE",
            target = "Lcom/cyberday1/neoorigins/api/condition/LocationCondition;formatSummary()Ljava/lang/String;"))
    private String hf$spawnPt(com.cyberday1.neoorigins.api.condition.LocationCondition cond) {
        String s = cond.formatSummary();
        String[][] tr = {{"Spawns in:", "Nasce em:"}, {"Spawn in:", "Nasce em:"}, {"Overworld", "Superfície"}, {"The Nether", "Nether"},
                {"The End", "End"}, {" biomes", ""}, {" biome", ""}, {"Ocean", "Oceanos"}, {"Deep Dark", "Escuro Profundo"},
                {"Forest", "Florestas"}, {"Jungle", "Selvas"}, {"Desert", "Desertos"}, {"Mountain", "Montanhas"}, {"Snowy", "Gelados"},
                {"Swamp", "Pântanos"}, {"Cave", "Cavernas"}, {"Underground", "Subterrâneo"}, {"Plains", "Planícies"}, {"Badlands", "Ermos"},
                {"Mushroom", "Ilhas de cogumelo"}, {"Taiga", "Taigas"}, {"Savanna", "Savanas"}, {"Beach", "Praias"}, {"River", "Rios"}};
        for (String[] p : tr) s = s.replace(p[0], p[1]);
        return s;
    }
}
