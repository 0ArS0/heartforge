package dev.porting.balance.tier;

import com.cyberday1.neoorigins.power.builtin.AttributeModifierPower;
import com.cyberday1.neoorigins.service.ActiveOriginService;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Keeps in the body what the race, its evolution and the class give it (life, strength, speed...).
 * NeoOrigins 2.2.38 only hands these out at the moment a power is gained: choosing a race again (/neoorigins gui, an orb)
 * goes through ActiveOriginService.applyOriginPowers, which sweeps the modifiers and gives back only Origin.powers(), never
 * those of the evolution, so an Apex dragon walked around without his life, attack and speed until he logged in again.
 * Every two seconds whatever is missing is put back. Granting again is harmless: AttributeModifierPower adds a modifier only when
 * it is not there, and leaves the conditional ones to its own tick. Only loaded when NeoOrigins is installed.
 */
public final class LineageBody {
    private LineageBody() {}

    public static void register(IEventBus bus) {
        bus.addListener(ServerTickEvent.Post.class, e -> {
            int t = e.getServer().getTickCount();
            for (ServerPlayer p : e.getServer().getPlayerList().getPlayers()) {
                if ((t + p.getId()) % 40 == 0 && p.isAlive()) mend(p);
            }
        });
    }

    private static void mend(ServerPlayer p) {
        ActiveOriginService.forEach(p, h -> {
            if (h.type() instanceof AttributeModifierPower) h.onGranted(p);
        });
    }
}
