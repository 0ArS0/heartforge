package dev.porting.balance.tier;

import fuzs.fantasticwings.flight.FlightCapability;
import fuzs.fantasticwings.init.ModRegistry;
import fuzs.puzzleslib.api.network.v3.PlayerSet;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * After a grown dragon's Impulso Alar the wings open by themselves and keep beating (Fantastic Wings flight). They
 * can't open on the ground (FlightCapabilityMixin), so the opening waits for the first tick he is airborne, for at
 * most WAIT ticks. Only loaded when Fantastic Wings is present.
 */
public final class DragonTakeoff {
    private DragonTakeoff() {}

    static final int WAIT = 20;
    private static final Map<UUID, Long> PENDING = new HashMap<>();

    static void queue(ServerPlayer sp) {
        PENDING.put(sp.getUUID(), sp.serverLevel().getGameTime() + WAIT);
    }

    public static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> PENDING.remove(e.getEntity().getUUID()));
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (PENDING.isEmpty()) return;
            PENDING.entrySet().removeIf(en -> {
                ServerPlayer sp = e.getServer().getPlayerList().getPlayer(en.getKey());
                if (sp == null || sp.serverLevel().getGameTime() > en.getValue()) return true;
                if (sp.onGround()) return false;            // still leaving the ground
                FlightCapability cap = ModRegistry.FLIGHT_CAPABILITY.get(sp);
                if (cap != null && !cap.isFlying() && cap.canFly()) {
                    cap.setIsFlying(true, PlayerSet.ofPlayer(sp));              // his own game first: it moves him
                    ModRegistry.FLIGHT_CAPABILITY.setChanged(cap, PlayerSet.nearPlayer(sp));   // and the ones watching
                }
                return true;
            });
        });
    }
}
