package dev.porting.balance.client;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/**
 * Walking with the world map open. A screen normally lets go of every movement key; while the full-screen map
 * (Hoofprint) is up, the movement keys keep following the keyboard, so the traveller reads the map on the move.
 */
public final class MapWalk {
    private MapWalk() {}

    private static final String MAP_SCREEN = "garden.hestia.hoofprint.HoofprintScreen";
    private static boolean wasOpen;

    public static void register(IEventBus gameBus) {
        gameBus.addListener(ClientTickEvent.Pre.class, e -> {
            Minecraft mc = Minecraft.getInstance();
            boolean open = mc.player != null && mc.screen != null && mc.screen.getClass().getName().equals(MAP_SCREEN);
            if (!open && !wasOpen) return;
            var o = mc.options;
            KeyMapping[] keys = {o.keyUp, o.keyDown, o.keyLeft, o.keyRight, o.keyJump, o.keySprint, o.keyShift};
            long window = mc.getWindow().getWindow();
            for (KeyMapping k : keys) {
                InputConstants.Key key = k.getKey();
                if (key.getType() != InputConstants.Type.KEYSYM || key.getValue() <= 0) continue;
                // on the tick the map closes, hand the keys back in their true state too
                k.setDown(InputConstants.isKeyDown(window, key.getValue()));
            }
            wasOpen = open;
        });
    }
}
