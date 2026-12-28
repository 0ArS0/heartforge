package dev.porting.balance.client;

import java.nio.file.Files;
import java.nio.file.Path;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.util.Mth;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.ScreenEvent;

/** Something of ours on the hud that is dragged on the screen where the bars of the lineage are moved (NeoOrigins, key H). Its place is kept in config/heartforge. */
abstract class MovableHud {
    private static final String EDITOR = "com.cyberday1.neoorigins.client.ResourceHudEditorScreen";

    final int wide, high;
    private final String file;
    private float px = -1, py = -1;                   // where it was put, as a part of the free width and height; -1 = its own corner
    private boolean loaded, dragging;
    private double grabX, grabY;

    MovableHud(String file, int wide, int high) {
        this.file = file;
        this.wide = wide;
        this.high = high;
    }

    /** Its own place, where it is until someone moves it. */
    abstract int homeX(int width);

    abstract int homeY(int height);

    /** Has whoever is moving things any use for it? */
    abstract boolean wanted();

    abstract void sample(GuiGraphics g, int x, int y);

    abstract Component name();

    static boolean editor(Screen s) { return s != null && s.getClass().getName().equals(EDITOR); }

    final boolean editing(Screen s) { return editor(s) && wanted(); }

    // ---- where it is
    private Path file() { return FMLPaths.CONFIGDIR.get().resolve("heartforge").resolve(file); }

    private void load() {
        if (loaded) return;
        loaded = true;
        try {
            if (!Files.exists(file())) return;
            String[] at = Files.readString(file()).trim().split(" ");
            px = Mth.clamp(Float.parseFloat(at[0]), 0, 1);
            py = Mth.clamp(Float.parseFloat(at[1]), 0, 1);
        } catch (Exception e) {
            px = py = -1;
        }
    }

    private void save() {
        try {
            Files.createDirectories(file().getParent());
            if (px < 0) Files.deleteIfExists(file());
            else Files.writeString(file(), px + " " + py);
        } catch (Exception ignored) {
        }
    }

    final int x(int width) { load(); return px < 0 ? homeX(width) : Math.round(px * (width - wide)); }

    final int y(int height) { load(); return py < 0 ? homeY(height) : Math.round(py * (height - high)); }

    final boolean over(Screen s, double mx, double my) {
        int x = x(s.width), y = y(s.height);
        return mx >= x && mx < x + wide && my >= y && my < y + high;
    }

    // ---- the screen that moves the bars
    final void listen(IEventBus bus) {
        bus.addListener(ScreenEvent.Render.Post.class, e -> {
            Screen s = e.getScreen();
            if (!editing(s)) return;
            GuiGraphics g = e.getGuiGraphics();
            int x = x(s.width), y = y(s.height);
            g.pose().pushPose();
            g.pose().translate(0, 0, 200);
            sample(g, x, y);
            if (dragging || over(s, e.getMouseX(), e.getMouseY())) g.renderOutline(x - 2, y - 2, wide + 4, high + 4, dragging ? 0xFFFFD668 : 0xFFB07A26);
            var font = Minecraft.getInstance().font;
            Component name = name();
            int w = font.width(name);
            g.drawString(font, name, Mth.clamp(x + wide / 2 - w / 2, 2, Math.max(2, s.width - w - 2)), y >= 14 ? y - 12 : y + high + 4, 0xE9E2D6);
            g.pose().popPose();
        });
        bus.addListener(ScreenEvent.MouseButtonPressed.Pre.class, e -> {
            Screen s = e.getScreen();
            if (!editing(s) || e.getButton() != 0) return;
            for (var c : s.children())                                                     // "Reset" puts it back in its corner too
                if (c instanceof AbstractWidget w && w.isMouseOver(e.getMouseX(), e.getMouseY())) {
                    if (w.getMessage().getContents() instanceof TranslatableContents t && t.getKey().equals("screen.neoorigins.hud_editor.reset")) { px = py = -1; save(); }
                    return;
                }
            if (!over(s, e.getMouseX(), e.getMouseY())) return;
            dragging = true;
            grabX = e.getMouseX() - x(s.width);
            grabY = e.getMouseY() - y(s.height);
            e.setCanceled(true);
        });
        bus.addListener(ScreenEvent.MouseDragged.Pre.class, e -> {
            if (!dragging || !editing(e.getScreen())) return;
            px = (float) Mth.clamp((e.getMouseX() - grabX) / (e.getScreen().width - wide), 0, 1);
            py = (float) Mth.clamp((e.getMouseY() - grabY) / (e.getScreen().height - high), 0, 1);
            e.setCanceled(true);
        });
        bus.addListener(ScreenEvent.MouseButtonReleased.Pre.class, e -> {
            if (!dragging) return;
            dragging = false;
            save();
            if (editing(e.getScreen())) e.setCanceled(true);
        });
        bus.addListener(ScreenEvent.Closing.class, e -> {
            if (!dragging) return;
            dragging = false;
            save();
        });
    }
}
