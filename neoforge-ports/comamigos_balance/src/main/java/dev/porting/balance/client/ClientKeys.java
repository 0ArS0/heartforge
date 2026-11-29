package dev.porting.balance.client;

import net.minecraft.client.gui.screens.Screen;

/** Client-only key state, kept out of common item classes (only called when running on the client). */
public final class ClientKeys {
    private ClientKeys() {}

    public static boolean shift() {
        return Screen.hasShiftDown();
    }
}
