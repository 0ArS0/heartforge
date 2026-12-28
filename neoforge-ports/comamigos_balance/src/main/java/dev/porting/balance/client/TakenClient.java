package dev.porting.balance.client;

import dev.porting.balance.tier.TakenHearts;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/** Taken hearts of the Coração Caído, on the side of who sees. */
public final class TakenClient {
    private TakenClient() {}

    public static Player me() {
        return Minecraft.getInstance().player;
    }

    public static void changed(TakenHearts.Sync s) {
    }

    public static void register(IEventBus bus) {
        bus.addListener(ClientPlayerNetworkEvent.LoggingOut.class, e -> TakenHearts.SEEN.clear());
        bus.addListener(ClientTickEvent.Pre.class, e -> {
            LocalPlayer p = Minecraft.getInstance().player;      // Obsidilith: he sinks (his own client moves him)
            if (p != null && p.isInWater() && !p.getAbilities().flying && TakenHearts.has(p, "obsidilith")) p.setDeltaMovement(p.getDeltaMovement().add(0, -0.03, 0));
        });
    }
}
