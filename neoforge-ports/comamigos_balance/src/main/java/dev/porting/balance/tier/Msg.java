package dev.porting.balance.tier;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Player;

/** All Heartforge messages go to the player's own chat (not the action bar), with optional per-type cooldowns. */
public final class Msg {
    private Msg() {}

    private static final Map<String, Long> LAST = new ConcurrentHashMap<>();

    /** Messages that can fire in bursts get a cooldown (ticks), looked up by their translation key. */
    private static final Map<String, Integer> COOLDOWN = Map.ofEntries(
            Map.entry("comamigos_balance.lock.item", 100),
            Map.entry("comamigos_balance.lock.harvest", 100),
            Map.entry("comamigos_balance.lock.dimension", 100),
            Map.entry("comamigos_balance.lock.spell", 400),
            Map.entry("comamigos_balance.lock.weapon", 600),
            Map.entry("comamigos_balance.lock.tool", 600),
            Map.entry("comamigos_balance.lock.ranged", 600),
            Map.entry("comamigos_balance.lock.armor", 600),
            Map.entry("comamigos_balance.lock.arrow_broke", 100),
            Map.entry("comamigos_balance.reset.sneak", 60),
            Map.entry("comamigos_balance.reset.denied", 60),
            Map.entry("comamigos_balance.boss_heart.sneak", 60),
            Map.entry("comamigos_balance.heart.too_early", 60),
            Map.entry("comamigos_balance.heart.already", 60));

    public static void chat(Player p, Component c) {
        if (c.getContents() instanceof net.minecraft.network.chat.contents.TranslatableContents tc) {
            Integer cd = COOLDOWN.get(tc.getKey());
            if (cd != null) {
                chat(p, tc.getKey(), c, cd, true);
                return;
            }
        }
        p.displayClientMessage(c, false);
    }

    private static void chat(Player p, String type, Component c, int cooldownTicks, boolean direct) {
        long now = p.level().getGameTime();
        String k = p.getUUID() + "|" + type;
        Long last = LAST.get(k);
        if (last != null && now - last < cooldownTicks && now >= last) return;
        LAST.put(k, now);
        p.displayClientMessage(c, false);
    }

    /** Sends at most once every {@code cooldownTicks} for this player and message type. */
    public static void chat(Player p, String type, Component c, int cooldownTicks) {
        long now = p.level().getGameTime();
        String k = p.getUUID() + "|" + type;
        Long last = LAST.get(k);
        if (last != null && now - last < cooldownTicks && now >= last) return;
        LAST.put(k, now);
        p.displayClientMessage(c, false);
    }

    static void forget(UUID id) {
        LAST.keySet().removeIf(k -> k.startsWith(id + "|"));
    }
}
