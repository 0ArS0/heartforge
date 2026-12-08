package dev.porting.balance.client;

import net.minecraft.Util;
import net.neoforged.fml.loading.FMLPaths;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;

/**
 * Client: an honest loading bar. Minecraft's bar counts tasks, not time, and the last task (baking models, then the
 * recipe viewers and Create's ponder, all on the render thread) takes about a minute with this pack, so the vanilla
 * bar sits full for that long (measured 2026-12-08: bar full at 15:27:00, menu at 15:28:01).
 * <p>
 * We remember how long each kind of load took last time and move the bar by elapsed time against that. It only fills
 * when the load really ends; a slower-than-usual load creeps towards the end instead of stopping full. With no
 * history yet (first start after install) the game's own progress is shown, as before.
 */
public final class LoadingEta {
    private LoadingEta() {}

    private static final Path FILE = FMLPaths.CONFIGDIR.get().resolve("heartforge").resolve("carregamento.properties");
    private static Properties props;
    private static Object current;      // the overlay being timed
    private static long start;
    private static float shown;
    private static boolean saved;
    private static boolean timed;

    private static Properties props() {
        if (props == null) {
            props = new Properties();
            try (var in = Files.newInputStream(FILE)) { props.load(in); } catch (Exception ignored) { }
        }
        return props;
    }

    /**
     * Progress to draw. {@code overlay} identifies one loading screen, {@code kind} which history to use
     * ("inicio" for the startup one, "recarga" for later reloads), {@code actual} the game's own value and
     * {@code done} whether the load has finished (the overlay started fading out).
     */
    public static float progress(Object overlay, String kind, float actual, boolean done) {
        long now = Util.getMillis();
        if (overlay != current) { current = overlay; start = now; shown = 0f; saved = false; }
        if (done) {
            if (!saved) { saved = true; remember(kind, now - start); }
            return shown = 1f;
        }
        long expected = expected(kind);
        timed = expected > 0;
        if (!timed) return shown = Math.max(shown, actual);
        double t = (now - start) / (double) expected;
        // up to 95% on schedule, then a slow creep that never reaches the end on its own
        double p = t < 1 ? 0.95 * t : 0.95 + 0.045 * (1 - Math.exp(-(t - 1) * 2));
        return shown = Math.max(shown, (float) p);
    }

    /** True when this PC already has a measured time: then the bar runs by time and shows the percentage. */
    public static boolean timed() { return timed; }

    /** The value drawn last, so an extra frame never moves the bar backwards. */
    public static float lastShown() { return shown; }

    private static long expected(String kind) {
        try { return Long.parseLong(props().getProperty(kind, "0")); } catch (NumberFormatException e) { return 0; }
    }

    private static void remember(String kind, long ms) {
        if (ms < 1000) return;              // a reload that blinked by tells us nothing
        long old = expected(kind);
        long next = old > 0 ? (old + ms) / 2 : ms;     // average with the last value: one odd start doesn't throw it off
        props().setProperty(kind, Long.toString(next));
        try {
            Files.createDirectories(FILE.getParent());
            try (var out = Files.newOutputStream(FILE)) {
                props().store(out, "Heartforge: quanto o carregamento levou (ms), para a barra andar pelo tempo");
            }
        } catch (Exception ignored) { }
    }
}
