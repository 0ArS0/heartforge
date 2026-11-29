package dev.porting.balance.client;

import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ViewportEvent;

import java.lang.reflect.Method;

/**
 * Ok Zoomer narrows the view at the very end of GameRenderer#getFov. Amnetic (the render library that ships inside
 * Asterion) also hooks the end of that method and, for the world view, returns its own value before Ok Zoomer's turn:
 * the zoom key then only "zooms" the hand (it slides out of view) and the world stays as it was. With both mods
 * present we apply Ok Zoomer's zoom ourselves one step earlier, in NeoForge's field-of-view event, which runs before
 * either of them. The hand keeps being zoomed by Ok Zoomer itself.
 */
public final class ZoomFix {
    private ZoomFix() {}

    private static Method active, mode, apply;
    private static boolean broken;

    private static Object station;
    private static Method stationActive, stationFov;
    private static boolean stationBroken;

    /**
     * Same story for the cooking stations (Diegesis): the scene asks for a narrow view so the pot fills the screen,
     * Amnetic answers first with the player's own setting and the pot ends up small and far. Applied here instead.
     */
    private static void stationFov(ViewportEvent.ComputeFov e) {
        if (stationBroken || !e.usedConfiguredFov()) return;
        try {
            if (station == null) {
                Class<?> c = Class.forName("com.pockyl.diegesis.impl.client.focus.FocusController");
                station = c.getMethod("get").invoke(null);
                stationActive = c.getMethod("isActive");
                stationFov = c.getMethod("fov", double.class);
            }
            if ((Boolean) stationActive.invoke(station)) e.setFOV((Double) stationFov.invoke(station, e.getFOV()));
        } catch (ReflectiveOperationException | RuntimeException | LinkageError ex) {
            stationBroken = true;
        }
    }

    public static void register(IEventBus gameBus) {
        gameBus.addListener(EventPriority.LOWEST, ViewportEvent.ComputeFov.class, ZoomFix::stationFov);
        gameBus.addListener(EventPriority.LOWEST, ViewportEvent.ComputeFov.class, e -> {
            if (broken || !e.usedConfiguredFov()) return;
            try {
                if (active == null) {
                    Class<?> zoom = Class.forName("page.langeweile.ok_zoomer.zoom.Zoom");
                    active = zoom.getMethod("isTransitionActive");
                    mode = zoom.getMethod("getTransitionMode");
                }
                if (!(Boolean) active.invoke(null)) return;
                Object m = mode.invoke(null);
                if (m == null) return;
                if (apply == null || !apply.getDeclaringClass().isInstance(m)) {
                    apply = null;
                    for (Method x : m.getClass().getMethods()) {
                        if (x.getName().equals("applyZoom") && x.getParameterCount() == 2) apply = x;
                    }
                    if (apply == null) {
                        broken = true;
                        return;
                    }
                    apply.setAccessible(true);
                }
                e.setFOV(((Number) apply.invoke(m, (float) e.getFOV(), (float) e.getPartialTick())).doubleValue());
            } catch (ReflectiveOperationException | RuntimeException ex) {
                broken = true;
            }
        });
    }
}
