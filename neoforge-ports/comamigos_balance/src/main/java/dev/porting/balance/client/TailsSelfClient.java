package dev.porting.balance.client;

import java.util.UUID;
import net.enderturret.tailslegacy.common.client.part.ClientPlayerPartManager;
import net.enderturret.tailslegacy.common.part.PartsData;
import net.minecraft.client.Minecraft;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/** Shows the server's (race-merged) Tails parts on the local player and keeps them there (editor saves / reconnects). */
public final class TailsSelfClient {
    private TailsSelfClient() {}

    private static PartsData forced;
    private static int clock;

    public static void received(UUID uuid, PartsData data) {
        var p = Minecraft.getInstance().player;
        if (p == null || !p.getUUID().equals(uuid) || data == null) return;
        forced = data.deepCopy();
        ClientPlayerPartManager.get().set(uuid, forced.deepCopy());
    }

    private static java.util.Set<String> ids(PartsData d) {
        java.util.Set<String> out = new java.util.HashSet<>();
        for (var pi : d.getPartInfos()) if (!pi.isEmpty()) out.add(pi.getPartId() + "|" + pi.getSubTypeId());
        return out;
    }

    public static void register(IEventBus bus) {
        bus.addListener(ClientPlayerNetworkEvent.LoggingOut.class, e -> forced = null);
        bus.addListener(ClientTickEvent.Post.class, e -> {
            var p = Minecraft.getInstance().player;
            if (p == null || forced == null || ++clock % 20 != 0) return;
            var cur = ClientPlayerPartManager.get().get(p.getUUID());
            if (cur == null || !ids(forced).equals(ids(cur))) ClientPlayerPartManager.get().set(p.getUUID(), forced.deepCopy());
        });
    }
}
