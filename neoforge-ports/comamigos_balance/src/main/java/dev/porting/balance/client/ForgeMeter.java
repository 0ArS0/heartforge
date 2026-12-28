package dev.porting.balance.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import dev.porting.balance.ComamigosBalance;
import dev.porting.balance.tier.Kin;
import dev.porting.balance.tier.LairPiece;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RenderGuiLayerEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;

/**
 * The forge meter: with a lair piece in the hand, a small plate shows that same piece filling with fire from below. No number: the fire rises
 * with each pulse, sinks and dims while it cools, and the whole piece shines once tempered. It starts at the lower right corner and is moved
 * on the screen where the bars of the lineage are moved (NeoOrigins, key H). Images: looks3d/covil_medidor.py.
 */
public final class ForgeMeter {
    private ForgeMeter() {}

    private static final int W = 48, H = 50, ICON_W = 32, ICON_H = 40, OX = 8, OY = 7;
    /** What fills the piece, from dark to bright: fire; the souls of the pact; moonlight; sap; the light in the cracks. By lineage. */
    private static final int[][][] RAMPS = {
            {{92, 22, 8}, {150, 40, 10}, {214, 78, 14}, {250, 132, 28}, {255, 188, 66}, {255, 232, 150}},
            {{10, 74, 88}, {18, 128, 140}, {42, 184, 188}, {111, 228, 220}, {170, 244, 236}, {224, 255, 250}},
            {{38, 62, 120}, {70, 112, 184}, {116, 166, 226}, {168, 208, 250}, {214, 234, 255}, {250, 253, 255}},
            {{120, 62, 10}, {181, 98, 14}, {220, 138, 28}, {243, 178, 54}, {253, 213, 102}, {255, 240, 178}},
            {{44, 20, 112}, {74, 31, 208}, {106, 56, 240}, {138, 100, 255}, {184, 164, 255}, {230, 222, 255}}};
    private static final int[] FIRST = {0, 1, 3, 2, 4};                             // the book's order (LineageScreen.ownRace) against Kin's
    private static int[][] ramp = RAMPS[0];
    private static final int[][] SMOKE = {{18, 0}, {19, -2}, {18, -4}, {27, -1}, {28, -3}, {27, -6}, {23, -3}}, SPARKS = {{15, 3}, {22, 6}, {31, 4}, {27, 9}};
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "forge_meter");
    private static final Map<String, NativeImage> IMAGES = new HashMap<>();

    private static DynamicTexture canvas;
    private static String piece = "", plate = "plate";
    private static float shown;                       // the level on the screen: it slides after the real one
    private static long drawn = -1;
    private static boolean lifted;
    private static final MovableHud PLACE = new MovableHud("medidor.txt", W, H) {
        @Override int homeX(int width) { return width - W - 6; }

        @Override int homeY(int height) { return height - H - 14; }

        @Override boolean wanted() { return LineageScreen.ownRace() >= 0; }

        @Override void sample(GuiGraphics g, int x, int y) { draw(g, held(), x, y); }

        @Override Component name() { return Component.translatable(kin(held()).meter()); }
    };

    public static void register(IEventBus modBus, IEventBus bus) {
        modBus.addListener(RegisterGuiLayersEvent.class, e -> e.registerAbove(VanillaGuiLayers.SUBTITLE_OVERLAY,
                ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "forge_meter"), (g, delta) -> {
                    ItemStack held = held();
                    if (held == null || PLACE.editing(Minecraft.getInstance().screen)) return;
                    draw(g, held, PLACE.x(g.guiWidth()), PLACE.y(g.guiHeight()));
                }));
        modBus.addListener(net.neoforged.neoforge.client.event.RegisterClientReloadListenersEvent.class, e -> e.registerReloadListener(
                (net.minecraft.server.packs.resources.ResourceManagerReloadListener) m -> { IMAGES.values().forEach(NativeImage::close); IMAGES.clear(); }));
        // the captions of sounds live in the same corner: while the plate is there, they stand on top of it. Last of all, so that whoever
        // hides the captions has already done it and what is pushed here is always popped
        bus.addListener(EventPriority.LOWEST, RenderGuiLayerEvent.Pre.class, e -> {
            if (!e.getName().equals(VanillaGuiLayers.SUBTITLE_OVERLAY)) return;
            float up = lift(e.getGuiGraphics());
            if (up <= 0) return;                                                           // nobody else's screen is touched
            lifted = true;
            e.getGuiGraphics().pose().pushPose();
            e.getGuiGraphics().pose().translate(0, -up, 0);
        });
        bus.addListener(EventPriority.HIGHEST, RenderGuiLayerEvent.Post.class, e -> {
            if (!lifted || !e.getName().equals(VanillaGuiLayers.SUBTITLE_OVERLAY)) return;
            lifted = false;
            e.getGuiGraphics().pose().popPose();
        });
        PLACE.listen(bus);
    }

    private static ItemStack held() {
        Minecraft mc = Minecraft.getInstance();
        ItemStack s = mc.player == null ? ItemStack.EMPTY : mc.player.getMainHandItem();
        return s.getItem() instanceof LairPiece ? s : null;
    }

    private static float lift(GuiGraphics g) {
        if (held() == null) return 0;
        int left = PLACE.x(g.guiWidth()), top = PLACE.y(g.guiHeight()), floor = g.guiHeight() - 30;
        return left + W > g.guiWidth() - 130 && top + H > g.guiHeight() - 90 && top < floor ? floor - top + 3 : 0;
    }

    // ---- the picture
    private static NativeImage image(String name) {
        return IMAGES.computeIfAbsent(name, n -> {
            ResourceLocation at = ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "textures/gui/forge/" + n + ".png");
            try (var in = Minecraft.getInstance().getResourceManager().open(at)) {
                return NativeImage.read(in);
            } catch (java.io.IOException ex) {
                return new NativeImage(W, H, true);
            }
        });
    }

    /** Whose piece it is; with none in the hand, the lineage of whoever looks. */
    private static Kin kin(ItemStack held) {
        return held != null ? ((LairPiece) held.getItem()).kin : Kin.values()[FIRST[Math.max(0, LineageScreen.ownRace())]];
    }

    /** held null = only an example, for the screen where it is moved. */
    private static void draw(GuiGraphics g, ItemStack held, int x, int y) {
        Minecraft mc = Minecraft.getInstance();
        long now = mc.level == null ? 0 : mc.level.getGameTime();
        Kin kin = kin(held);
        ramp = RAMPS[kin.ordinal()];
        plate = kin == Kin.DRACONIC ? "plate" : "plate_" + kin.id;
        String name = held == null ? kin.pieces.get(1) : BuiltInRegistries.ITEM.getKey(held.getItem()).getPath();
        boolean ready = held != null && LairPiece.tempered(held);
        float real = held == null ? 0.55f : ready ? 1 : LairPiece.fill(held, now);
        if (canvas == null) {
            canvas = new DynamicTexture(W, H, false);
            mc.getTextureManager().register(PICTURE, canvas);
        }
        if (!name.equals(piece)) { piece = name; shown = real; drawn = -1; }
        long frame = net.minecraft.Util.getMillis() / 50;                                  // twenty pictures a second are plenty
        if (frame != drawn) {
            shown = Math.abs(real - shown) < 0.004f ? real : shown + (real - shown) * 0.25f;
            paint(canvas.getPixels(), shown, frame * 0.09f, held != null && !ready && shown > 0 && LairPiece.cooling(held, now), ready);
            canvas.upload();
            drawn = frame;
        }
        RenderSystem.enableBlend();
        g.blit(PICTURE, x, y, 0, 0, W, H, W, H);
        RenderSystem.disableBlend();
    }

    private static int rgb(double r, double g, double b) {                                 // NativeImage keeps its colours as ABGR
        return 0xFF000000 | (int) Mth.clamp(b, 0, 255) << 16 | (int) Mth.clamp(g, 0, 255) << 8 | (int) Mth.clamp(r, 0, 255);
    }

    private static int of(int[] c, double k) { return rgb(c[0] * k, c[1] * k, c[2] * k); }

    private static boolean solid(NativeImage icon, int x, int y) {
        return x >= 0 && y >= 0 && x < ICON_W && y < ICON_H && (icon.getPixelRGBA(x, y) >>> 24) > 0;
    }

    private static void paint(NativeImage out, float fill, float t, boolean cooling, boolean ready) {
        out.copyFrom(image(ready ? plate + "_ready" : plate));
        NativeImage icon = image(piece);
        if (icon.getWidth() != ICON_W) return;
        int top = ICON_H, low = 0;
        for (int y = 0; y < ICON_H; y++) for (int x = 0; x < ICON_W; x++) if (solid(icon, x, y)) { top = Math.min(top, y); low = Math.max(low, y + 1); }
        double line = low - (low - top) * fill + (fill <= 0 ? 3 : 0);
        for (int y = 0; y < ICON_H; y++)
            for (int x = 0; x < ICON_W; x++) {
                double wave = line + 0.9 * Math.sin(x * 0.55 + t) + 0.5 * Math.sin(x * 1.3 - t);
                int X = x + OX, Y = y + OY;
                if (!solid(icon, x, y)) {
                    if (solid(icon, x + 1, y) || solid(icon, x - 1, y) || solid(icon, x, y + 1) || solid(icon, x, y - 1))
                        out.setPixelRGBA(X, Y, ready ? of(ramp[4], 1) : y >= wave ? of(ramp[1], 1.15) : rgb(9, 7, 11));
                    continue;
                }
                int c = icon.getPixelRGBA(x, y), r = c & 255, gr = c >> 8 & 255, b = c >> 16 & 255;
                double lum = (r + gr + b) / 3.0;
                if (ready) {
                    double shine = 1.12 + 0.10 * Math.sin(t * 0.5 + (x + y) * 0.18);
                    out.setPixelRGBA(X, Y, rgb(r * shine + ramp[4][0] * 0.13, gr * shine + ramp[4][1] * 0.11, b * shine + ramp[4][2] * 0.07));
                } else if (y >= wave) {                                                     // the fire keeps the relief of the piece
                    if (y - wave < 1.2) { out.setPixelRGBA(X, Y, cooling ? of(ramp[3], 0.92) : of(ramp[5], 1.04)); continue; }
                    double k = lum / 255 * 3.4 + 1.2 + 1.5 * Math.max(0, 1 - (y - wave) / 5) + 0.5 * Math.sin(x * 0.8 + y * 0.6 + t) - (cooling ? 1.3 : 0);
                    int[] f = ramp[(int) Mth.clamp(k, 0, 5)];
                    out.setPixelRGBA(X, Y, rgb(f[0], f[1], f[2]));
                } else {                                                                    // cold: a shadow of itself
                    double v = 22 + lum * 0.34;
                    out.setPixelRGBA(X, Y, rgb(v * 0.92, v * 0.94, v * 1.1));
                }
            }
        if (ready || fill <= 0.01f) return;
        int step = (int) (t * 1.5);
        if (cooling) for (int i = 0; i < SMOKE.length; i++) {
            int Y = (int) line + OY + SMOKE[i][1] - 3 - (step + i) % 3;
            if (Y >= 0 && Y < H) out.setPixelRGBA(SMOKE[i][0], Y, rgb(128, 124, 136));
        } else for (int i = 0; i < SPARKS.length; i++) {
            int Y = (int) line + OY - (SPARKS[i][1] + step * 2 + i) % 11;
            if (Y > 8 && Y < H - 8) out.setPixelRGBA(SPARKS[i][0], Y, of(ramp[4], 1));
        }
    }
}
