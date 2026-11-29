package dev.porting.balance.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.porting.balance.ComamigosBalance;
import dev.porting.balance.tier.Omen;
import dev.porting.balance.tier.Tiers;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

/** "Pressentimento" key (default U): asks the server how dangerous this place is and shows the answer for a few seconds. */
public final class OmenClient {
    private OmenClient() {}

    public static final KeyMapping KEY = new KeyMapping("key.comamigos_balance.omen", InputConstants.Type.KEYSYM,
            GLFW.GLFW_KEY_U, "key.categories.comamigos_balance");
    private static final long SHOW_MS = 7000, FADE_MS = 900;

    public static void register(IEventBus modBus, IEventBus gameBus) {
        modBus.addListener(RegisterKeyMappingsEvent.class, e -> e.register(KEY));
        modBus.addListener(RegisterGuiLayersEvent.class, e -> e.registerAbove(VanillaGuiLayers.BOSS_OVERLAY,
                ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "omen"), OmenClient::render));
        gameBus.addListener(ClientTickEvent.Post.class, e -> {
            while (KEY.consumeClick()) ask();
        });
        // menus open (inventory, chests, maps...): the game does not read key bindings there, so listen to the screen too
        gameBus.addListener(net.neoforged.neoforge.client.event.ScreenEvent.KeyPressed.Post.class, e -> {
            if (e.getScreen() instanceof net.minecraft.client.gui.screens.ChatScreen) return;
            if (e.getScreen().getFocused() instanceof net.minecraft.client.gui.components.EditBox) return;   // typing a name or a search
            if (KEY.isActiveAndMatches(InputConstants.getKey(e.getKeyCode(), e.getScanCode()))) ask();
        });
        // and draw the panel above the menu, not hidden behind it
        gameBus.addListener(net.neoforged.neoforge.client.event.ScreenEvent.Render.Post.class, e -> {
            e.getGuiGraphics().pose().pushPose();
            e.getGuiGraphics().pose().translate(0, 0, 400);
            render(e.getGuiGraphics(), null);
            e.getGuiGraphics().pose().popPose();
        });
    }

    private static long lastAsk;

    private static void ask() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.getConnection() == null || System.currentTimeMillis() - lastAsk < 300) return;
        lastAsk = System.currentTimeMillis();
        PacketDistributor.sendToServer(new Omen.Ask());
    }

    private static String zoneName(String type) {
        return switch (type) {
            case "" -> "Terras Calmas";
            case "adventure" -> "Terras Selvagens";
            case "dungeon" -> "Masmorra";
            case "heroic", "boss", "boss_dungeon" -> "Covil de um Grande Chefe";
            case "settlement" -> "Povoado";
            case "apocalypse" -> "Terras do Apocalipse";
            case "mythic" -> "Lugar Mítico";
            default -> Character.toUpperCase(type.charAt(0)) + type.substring(1).replace('_', ' ');
        };
    }

    private static void render(GuiGraphics g, DeltaTracker delta) {
        Omen.Info info = Omen.last;
        Minecraft mc = Minecraft.getInstance();
        if (info == null || mc.player == null || mc.options.hideGui) return;
        long age = System.currentTimeMillis() - Omen.lastAt;
        if (age > SHOW_MS) return;
        float alpha = age < 200 ? age / 200f : age > SHOW_MS - FADE_MS ? (SHOW_MS - age) / (float) FADE_MS : 1f;
        int a = Mth.clamp(Math.round(alpha * 255), 8, 255);
        Font font = mc.font;

        List<Component> lines = new ArrayList<>();
        lines.add(Tiers.name(info.tier()));
        String zone = zoneName(info.zone()) + (info.zoneLevel() > 0 && !info.zone().equals("settlement") ? "  ·  nível " + info.zoneLevel() : "");
        lines.add(Component.literal(zone).withStyle(s -> s.withColor(info.zoneLevel() >= 4 ? 0xFF6A5A : info.zoneLevel() >= 2 ? 0xFFB050 : 0xE8E0C8)));
        if (info.zoneHp() > 0 || info.zoneDmg() > 0 || info.zoneArmor() > 0) {
            lines.add(Component.literal("As criaturas daqui: +" + info.zoneHp() + "% de vida, +" + info.zoneDmg() + "% de dano"
                    + (info.zoneArmor() > 0 ? ", +" + info.zoneArmor() + " de armadura" : "")).withStyle(s -> s.withColor(0xC8C0B0)));
        } else {
            lines.add(Component.literal("As criaturas daqui não têm reforço.").withStyle(s -> s.withColor(0xA0A898)));
        }
        if (info.players() > 1 && (info.partyHp() > 0 || info.partyDmg() > 0)) {
            lines.add(Component.literal(info.players() + " aventureiros no mundo: as criaturas ganham +" + info.partyHp() + "% de vida e +"
                    + info.partyDmg() + "% de dano").withStyle(s -> s.withColor(0xB0B8C8)));
        } else {
            lines.add(Component.literal("Você está só no mundo: as criaturas não se fortalecem pelo grupo.").withStyle(s -> s.withColor(0xA0A898)));
        }

        Component title = Component.literal("✦ Pressentimento ✦").withStyle(s -> s.withColor(0xE8C060));
        int w = font.width(title);
        for (Component c : lines) w = Math.max(w, font.width(c));
        w += 16;
        int h = 10 + 12 + lines.size() * 11 + 4;
        int x = (g.guiWidth() - w) / 2, y = 24;
        int tierColor = Tiers.color(info.tier());
        g.fill(x, y, x + w, y + h, (Math.round(a * 0.72f) << 24) | 0x120E0A);
        int border = (a << 24) | (tierColor & 0xFFFFFF);
        g.fill(x, y, x + w, y + 1, border);
        g.fill(x, y + h - 1, x + w, y + h, border);
        g.fill(x, y, x + 1, y + h, border);
        g.fill(x + w - 1, y, x + w, y + h, border);
        int ty = y + 6;
        g.drawString(font, title, x + (w - font.width(title)) / 2, ty, (a << 24) | 0xFFFFFF, true);
        ty += 14;
        for (Component c : lines) {
            FormattedCharSequence seq = c.getVisualOrderText();
            g.drawString(font, seq, x + (w - font.width(seq)) / 2, ty, (a << 24) | 0xFFFFFF, true);
            ty += 11;
        }
    }
}
