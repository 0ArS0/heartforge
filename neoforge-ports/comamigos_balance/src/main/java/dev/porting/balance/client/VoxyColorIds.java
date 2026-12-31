package dev.porting.balance.client;

import com.mojang.logging.LogUtils;
import java.lang.reflect.Field;
import java.util.Map;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.registries.IdMappingEvent;

/**
 * Roxy (Voxy's adapter) keeps a table "block number -> who colours it", made once per game. Block numbers change between a solo world and the
 * server, so whoever went from one to the other without closing the game had the distant terrain ask the wrong mod for a colour, and the game
 * closed ("Cannot get property uncovered ... in Block{subwild:deepslate_speleothem}", 2026-11-21, 12-03 and 12-31).
 * Here the table is thrown away whenever the numbers change, and Roxy makes it again by itself. Without Roxy nothing happens.
 */
public final class VoxyColorIds {
    private VoxyColorIds() {}
    private static Map<?, ?> table;
    private static boolean missing;

    public static void register(IEventBus bus) {
        bus.addListener(IdMappingEvent.class, e -> forget());
        bus.addListener(EventPriority.HIGHEST, ClientPlayerNetworkEvent.LoggingIn.class, e -> forget());
    }

    private static void forget() {
        if (missing) return;
        try {
            if (table == null) {
                Field f = Class.forName("net.rasanovum.roxy.bridge.RoxyColorBridge").getDeclaredField("MAPPERS");
                f.setAccessible(true);
                table = (Map<?, ?>) f.get(null);
            }
            synchronized (table) { table.clear(); }                 // the same lock Roxy takes to read it
        } catch (ClassNotFoundException e) {
            missing = true;
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            missing = true;
            LogUtils.getLogger().warn("Heartforge: Roxy's colour table could not be renewed; going from a solo world to the server may close the game", e);
        }
    }
}
