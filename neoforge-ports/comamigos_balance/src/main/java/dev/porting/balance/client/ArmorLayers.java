package dev.porting.balance.client;

import com.mojang.blaze3d.systems.RenderSystem;
import dev.porting.balance.ComamigosBalance;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Player;

/**
 * Armour past its first full row, told as the hearts tell it: the row stays whole, what is beyond it is painted over from the left in the
 * colour of that layer, and the number of layers stands beside it. Drawn over DetailArmorBar's row by {@code mixin/ArmorLayersMixin}.
 */
public final class ArmorLayers {
    private ArmorLayers() {}

    private static final ResourceLocation ICONS = ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "textures/gui/armor_layer.png");   // whole, left half
    private static final ResourceLocation DIGITS = ResourceLocation.fromNamespaceAndPath("overflowingbars", "textures/font/tiny_numbers.png");      // the ones beside the hearts
    private static final int[] COLOR = {0xEB7F1C, 0xD8342B, 0x8A5CE0, 0xF2D34B};                                                                   // second layer, third...
    private static final int ROW = 20;

    public static void draw(GuiGraphics g, Player p, int y) {
        int armor = p.getArmorValue();
        if (armor <= ROW) return;
        int layer = (armor + ROW - 1) / ROW, over = (armor - 1) % ROW + 1, x = g.guiWidth() / 2 - 91;
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        for (int i = 0; i < 10; i++) {
            if (layer > 2) icon(g, x + i * 8, y, 9, COLOR[(layer - 3) % COLOR.length]);
            if (i * 2 + 1 <= over) icon(g, x + i * 8, y, i * 2 + 1 < over ? 9 : 5, COLOR[(layer - 2) % COLOR.length]);
        }
        count(g, x - 2, y, layer);
        g.setColor(1, 1, 1, 1);
        RenderSystem.disableBlend();
    }

    private static void icon(GuiGraphics g, int x, int y, int width, int color) {
        g.setColor((color >> 16 & 255) / 255f, (color >> 8 & 255) / 255f, (color & 255) / 255f, 1);
        g.blit(ICONS, x, y, 0, 0, width, 9, 9, 9);
    }

    private static void count(GuiGraphics g, int right, int y, int n) {
        g.setColor(1, 1, 1, 1);
        Minecraft mc = Minecraft.getInstance();
        if (n > 9 || mc.getResourceManager().getResource(DIGITS).isEmpty()) {
            g.drawString(mc.font, n + "x", right - mc.font.width(n + "x"), y + 1, 0xFFFFFF);
            return;
        }
        glyph(g, right - 7, y + 2, 5 * n, 0);
        glyph(g, right - 3, y + 2, 0, 7);
    }

    private static void glyph(GuiGraphics g, int x, int y, int u, int v) {
        g.setColor(0, 0, 0, 1);
        for (int[] d : new int[][] {{-1, 0}, {1, 0}, {0, -1}, {0, 1}}) g.blit(DIGITS, x + d[0], y + d[1], u, v, 3, 5, 256, 256);
        g.setColor(1, 1, 1, 1);
        g.blit(DIGITS, x, y, u, v, 3, 5, 256, 256);
    }
}
