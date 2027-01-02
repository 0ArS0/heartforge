package dev.porting.balance.tier;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Near a key boss of the progression (the ones whose heart forges a Tier Heart, plus the final boss) while part of the
 * company (the whitelist) is far away or not even here: a narrative warning in chat, once every few minutes per boss. Nothing is said
 * only when the whole company stands near the boss.
 * Keep KEY_BOSSES in step with the "key" bosses of bosses.json.
 */
public final class BossProximity {
    private BossProximity() {}

    static final Set<String> KEY_BOSSES = Set.of(
            "aquamirae:captain_cornelia", "irons_spellbooks:dead_king", "mowziesmobs:ferrous_wroughtnaut", "minecraft:wither",
            "cataclysm:scylla", "minecraft:ender_dragon", "asterion:minotaur", "iceandfire:fire_dragon", "iceandfire:ice_dragon",
            "iceandfire:lightning_dragon", "bosses_of_mass_destruction:obsidilith", "comamigos_balance:a_forja_de_coracoes");
    static final double SENSE = 32, TOGETHER = 48;
    static final long COOLDOWN = 6000;   // 5 min per player and boss
    private static final Map<UUID, Map<UUID, Long>> LAST = new HashMap<>();

    public static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> LAST.remove(e.getEntity().getUUID()));
        bus.addListener(ServerTickEvent.Post.class, e -> {
            MinecraftServer s = e.getServer();
            if (s.getTickCount() % 40 != 7) return;
            List<ServerPlayer> online = s.getPlayerList().getPlayers();
            for (ServerPlayer sp : online) {
                if (sp.isSpectator() || !sp.isAlive()) continue;
                for (LivingEntity boss : sp.serverLevel().getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(SENSE),
                        m -> m.isAlive() && KEY_BOSSES.contains(EntityType.getKey(m.getType()).toString()) && threat(m))) {
                    check(s, sp, boss, online);
                }
            }
        });
    }

    /**
     * A slain dragon stays in the world as a carcass that still counts as a living creature, and a tamed one is nobody's
     * enemy: neither is a reason for a warning.
     */
    private static boolean threat(LivingEntity m) {
        if (m instanceof net.minecraft.world.entity.TamableAnimal pet && pet.isTame()) return false;
        try {
            return !Boolean.TRUE.equals(m.getClass().getMethod("isModelDead").invoke(m));
        } catch (ReflectiveOperationException notADragon) {
            return true;
        }
    }

    /** The company = everyone on the whitelist (online or not); without a whitelist, whoever is online. */
    private static void check(MinecraftServer s, ServerPlayer sp, LivingEntity boss, List<ServerPlayer> online) {
        List<Component> missing = new ArrayList<>();
        java.util.Set<String> seen = new java.util.HashSet<>();
        for (ServerPlayer o : online) {
            seen.add(o.getGameProfile().getName().toLowerCase(java.util.Locale.ROOT));
            if (o == sp || o.isSpectator()) continue;
            if (o.level() != boss.level() || o.distanceToSqr(boss) > TOGETHER * TOGETHER) missing.add(o.getDisplayName());
        }
        if (s.getPlayerList().isUsingWhitelist()) {
            for (String name : s.getPlayerList().getWhiteListNames()) {
                if (!seen.contains(name.toLowerCase(java.util.Locale.ROOT))) missing.add(Component.literal(name));
            }
        }
        if (missing.isEmpty()) return;
        long now = sp.serverLevel().getGameTime();
        Map<UUID, Long> mine = LAST.computeIfAbsent(sp.getUUID(), u -> new HashMap<>());
        Long last = mine.get(boss.getUUID());
        if (last != null && now - last < COOLDOWN) return;
        mine.put(boss.getUUID(), now);
        MutableComponent names = Component.empty();
        for (int i = 0; i < missing.size(); i++) {
            if (i > 0) names.append(Component.literal(i == missing.size() - 1 ? " e " : ", "));
            names.append(missing.get(i).copy().withStyle(ChatFormatting.YELLOW));
        }
        boolean one = missing.size() == 1;
        sp.sendSystemMessage(Component.empty()
                .append(Component.literal("Um arrepio corre pela nuca: ").withStyle(ChatFormatting.GRAY))
                .append(boss.getDisplayName().copy().withStyle(ChatFormatting.RED, ChatFormatting.BOLD))
                .append(Component.literal(" está perto, e a companhia não está reunida. ").withStyle(ChatFormatting.GRAY))
                .append(names)
                .append(Component.literal(one ? " ainda está longe daqui. " : " ainda estão longe daqui. ").withStyle(ChatFormatting.GRAY))
                .append(Component.literal("Os velhos cronistas diriam para esperar e chamar os outros.").withStyle(ChatFormatting.DARK_GRAY,
                        ChatFormatting.ITALIC)));
    }
}
