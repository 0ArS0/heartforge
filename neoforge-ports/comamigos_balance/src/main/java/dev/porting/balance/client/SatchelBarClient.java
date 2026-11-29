package dev.porting.balance.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.porting.balance.tier.SatchelBar;
import dev.porting.balance.tier.SatchelItem;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.core.NonNullList;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.RenderGuiLayerEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.client.settings.KeyConflictContext;
import net.neoforged.neoforge.client.settings.KeyModifier;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

/**
 * The satchel's nine slots as a leather bar under the hotbar, in every screen that shows the hotbar, and Shift+B to
 * trade the hotbar with the bag when no screen is open. Clicks are sent to the server (tier.SatchelBar), which owns
 * the contents; the bar only draws what the bag says.
 */
public final class SatchelBarClient {
    private SatchelBarClient() {}

    public static final KeyMapping KEY = new KeyMapping("key.comamigos_balance.satchel_swap", KeyConflictContext.IN_GAME, KeyModifier.SHIFT,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_B, "key.categories.comamigos_balance");

    private static final int EDGE = 0xFF2F1409, LEATHER = 0xFF7A3D1C, LIGHT = 0xFF9C4B22, WELL = 0xFF4A2110, STITCH = 0xFFD8904B;
    private static long swappedAt;

    /** Where the bar goes in this screen: {x of the first slot, y of the slots}, or null when it has no place there. */
    private static int[] place(AbstractContainerScreen<?> s, ItemStack bag) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || bag.isEmpty() || s instanceof CreativeModeInventoryScreen) return null;
        // the bag's own screen already shows these slots
        if (s.getMenu() instanceof ChestMenu c && c.getRowCount() == 1 && s.getTitle().getString().equals(bag.getHoverName().getString())) return null;
        int minX = Integer.MAX_VALUE, y = Integer.MIN_VALUE, found = 0;
        for (Slot slot : s.getMenu().slots) {
            if (slot.container == mc.player.getInventory() && slot.getContainerSlot() < 9) {
                minX = Math.min(minX, slot.x);
                y = Math.max(y, slot.y);
                found++;
            }
        }
        if (found < 9) return null;
        int by = s.getGuiTop() + y + 16 + 13;
        if (by + 20 > s.height) return null;
        return new int[]{s.getGuiLeft() + minX, by};
    }

    private static int slotAt(int[] at, double mx, double my) {
        if (at == null || my < at[1] - 1 || my >= at[1] + 17) return -1;
        int i = (int) Math.floor((mx - at[0] + 1) / 18.0);
        return i >= 0 && i < SatchelItem.SIZE && mx - at[0] + 1 >= 0 ? i : -1;
    }

    private static void frame(GuiGraphics g, int x0, int y0, int x1, int y1) {
        g.fill(x0, y0, x1, y1, EDGE);
        g.fill(x0 + 1, y0 + 1, x1 - 1, y1 - 1, LEATHER);
        g.fill(x0 + 1, y0 + 1, x1 - 1, y0 + 2, LIGHT);
        for (int x = x0 + 4; x < x1 - 4; x += 4) {                    // a seam along the top and bottom
            g.fill(x, y0 + 3, x + 2, y0 + 4, STITCH);
            g.fill(x, y1 - 4, x + 2, y1 - 3, STITCH);
        }
    }

    /** tipOnly: just the tooltip of the hovered slot (drawn last, above everything); else the bar itself. */
    private static void draw(AbstractContainerScreen<?> s, GuiGraphics g, int mx, int my, boolean tipOnly) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) return;
        ItemStack bag = SatchelBar.find(mc.player);
        int[] at = place(s, bag);
        if (at == null) return;
        NonNullList<ItemStack> items = SatchelBar.read(bag);
        int hover = slotAt(at, mx, my);
        if (tipOnly) {
            if (hover >= 0 && !items.get(hover).isEmpty() && s.getMenu().getCarried().isEmpty()) g.renderTooltip(mc.font, items.get(hover), mx, my);
            return;
        }
        // drawn with the screen's own slots (foreground pass), so the item held on the cursor and every tooltip stay above it
        g.pose().pushPose();
        g.pose().translate(-s.getGuiLeft(), -s.getGuiTop(), 0);
        frame(g, at[0] - 7, at[1] - 7, at[0] + 9 * 18 + 5, at[1] + 16 + 7);
        ItemStack tip = ItemStack.EMPTY;
        for (int i = 0; i < SatchelItem.SIZE; i++) {
            int x = at[0] + i * 18, y = at[1];
            g.fill(x - 1, y - 1, x + 17, y + 17, EDGE);
            g.fill(x, y, x + 16, y + 16, WELL);
            ItemStack st = items.get(i);
            if (!st.isEmpty()) {
                g.renderItem(st, x, y);
                g.renderItemDecorations(mc.font, st, x, y);
            }
            if (i == hover) {
                g.fill(x, y, x + 16, y + 16, 0x60FFFFFF);
                tip = st;
            }
        }
        g.pose().popPose();
    }

    /** The bag's stack under the cursor in this screen (empty when none): lets the recipe book look it up like any slot. */
    public static ItemStack stackAt(Screen screen, double mx, double my) {
        Minecraft mc = Minecraft.getInstance();
        int slot = hovered(screen, mx, my);
        return slot < 0 || mc.player == null ? ItemStack.EMPTY : SatchelBar.read(SatchelBar.find(mc.player)).get(slot);
    }

    private static int hovered(Screen screen, double mx, double my) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || !(screen instanceof AbstractContainerScreen<?> s)) return -1;
        return slotAt(place(s, SatchelBar.find(mc.player)), mx, my);
    }

    public static void register(IEventBus modBus, IEventBus gameBus) {
        modBus.addListener(RegisterKeyMappingsEvent.class, e -> e.register(KEY));
        gameBus.addListener(ScreenEvent.Render.Post.class, e -> {
            if (e.getScreen() instanceof AbstractContainerScreen<?> s) draw(s, e.getGuiGraphics(), e.getMouseX(), e.getMouseY(), true);
        });
        gameBus.addListener(net.neoforged.neoforge.client.event.ContainerScreenEvent.Render.Foreground.class, e ->
                draw(e.getContainerScreen(), e.getGuiGraphics(), e.getMouseX(), e.getMouseY(), false));
        gameBus.addListener(ScreenEvent.MouseButtonPressed.Pre.class, e -> {
            int slot = hovered(e.getScreen(), e.getMouseX(), e.getMouseY());
            if (slot < 0 || e.getButton() > 1) return;
            PacketDistributor.sendToServer(new SatchelBar.Click(slot, e.getButton(), Screen.hasShiftDown()));
            e.setCanceled(true);
        });
        gameBus.addListener(ScreenEvent.MouseButtonReleased.Pre.class, e -> {
            if (hovered(e.getScreen(), e.getMouseX(), e.getMouseY()) >= 0) e.setCanceled(true);   // not a click "outside the window"
        });
        gameBus.addListener(ClientTickEvent.Post.class, e -> {
            Minecraft mc = Minecraft.getInstance();
            while (KEY.consumeClick()) {
                if (mc.player != null && mc.screen == null && !SatchelBar.find(mc.player).isEmpty()) {
                    PacketDistributor.sendToServer(new SatchelBar.Swap());
                    swappedAt = net.minecraft.Util.getMillis();
                }
            }
        });
        // while the hotbar is showing the bag's things, it wears a leather frame (it slides up when the trade happens)
        gameBus.addListener(RenderGuiLayerEvent.Post.class, e -> {
            if (!e.getName().equals(VanillaGuiLayers.HOTBAR)) return;
            Minecraft mc = Minecraft.getInstance();
            if (mc.player == null || mc.options.hideGui) return;
            ItemStack bag = SatchelBar.find(mc.player);
            if (bag.isEmpty() || !SatchelBar.barUp(bag)) return;
            GuiGraphics g = e.getGuiGraphics();
            float t = Math.min(1f, (net.minecraft.Util.getMillis() - swappedAt) / 180f);
            int rise = Math.round((1 - t * t * (3 - 2 * t)) * 8);
            int cx = g.guiWidth() / 2, y0 = g.guiHeight() - 22 + rise;
            // the whole hotbar in leather: panel, wells, the chosen slot, then the things again on top of it
            frame(g, cx - 92, y0 - 1, cx + 92, y0 + 23);
            int sel = mc.player.getInventory().selected;
            for (int i = 0; i < 9; i++) {
                int x = cx - 88 + i * 20, y = y0 + 3;
                g.fill(x - 1, y - 1, x + 17, y + 17, EDGE);
                g.fill(x, y, x + 16, y + 16, WELL);
            }
            int sx = cx - 88 + sel * 20, sy = y0 + 3;
            g.fill(sx - 3, sy - 3, sx + 19, sy - 1, STITCH);
            g.fill(sx - 3, sy + 17, sx + 19, sy + 19, STITCH);
            g.fill(sx - 3, sy - 3, sx - 1, sy + 19, STITCH);
            g.fill(sx + 17, sy - 3, sx + 19, sy + 19, STITCH);
            for (int i = 0; i < 9; i++) {
                ItemStack st = mc.player.getInventory().items.get(i);
                if (st.isEmpty()) continue;
                int x = cx - 88 + i * 20, y = y0 + 3;
                g.renderItem(mc.player, st, x, y, i + 1);
                g.renderItemDecorations(mc.font, st, x, y);
            }
        });
    }
}
