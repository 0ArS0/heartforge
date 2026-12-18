package dev.porting.balance.client;

import dev.porting.balance.tier.WingLoad;
import fuzs.fantasticwings.FantasticWings;
import fuzs.fantasticwings.flight.FlightCapability;
import fuzs.fantasticwings.init.ModRegistry;
import fuzs.fantasticwings.network.ServerboundControlFlyingMessage;
import fuzs.puzzleslib.api.network.v3.PlayerSet;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/**
 * Dragon wings open with two quick taps of jump, the second one in the air (the wings mod itself only opens them
 * with its own key). Only for dragon wings (tier.WingLoad#glideOnly, #dragonFlight); landing folds them as usual.
 */
public final class GlideJump {
    private GlideJump() {}

    /** Longest gap between the two taps, in ticks (the same window vanilla gives the double tap for creative flight). */
    private static final int WINDOW = 7;
    private static boolean wasDown;
    private static long tick, lastTap = -100;

    public static void register(IEventBus gameBus) {
        gameBus.addListener(ClientTickEvent.Post.class, e -> {
            Minecraft mc = Minecraft.getInstance();
            LocalPlayer p = mc.player;
            boolean down = p != null && mc.screen == null && mc.options.keyJump.isDown();
            boolean pressed = down && !wasDown;
            wasDown = down;
            tick++;
            if (!pressed) return;
            boolean second = tick - lastTap <= WINDOW;
            lastTap = second ? -100 : tick;
            if (!second || p.onGround() || p.isInWater() || p.isInLava() || p.isPassenger() || p.onClimbable()
                    || p.getAbilities().flying || p.isFallFlying() || !(WingLoad.glideOnly(p) || WingLoad.dragonFlight(p))) return;
            FlightCapability cap = ModRegistry.FLIGHT_CAPABILITY.get(p);
            if (cap == null || cap.isFlying() || !cap.canFly()) return;
            cap.setIsFlying(true, PlayerSet.ofNone());
            FantasticWings.NETWORK.sendMessage(new ServerboundControlFlyingMessage(true));
        });
    }
}
