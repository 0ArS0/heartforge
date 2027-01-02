package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * What makes the key bosses of the progression demand a prepared company, without giving them more health:
 * <ul>
 * <li><b>No cowardice</b>: a blow from farther than {@code reach} blocks, or from more than {@link #HIGH} blocks above
 * a boss that walks, does not hurt it. If nobody stays within {@link #NEAR} blocks for {@link #FLEE_TICKS}, it mends
 * {@link #MEND} of its health per second, and once whole the fight is over (the haste below starts again).</li>
 * <li><b>Haste</b>: after {@link #HASTE_AFTER} of fight its blows grow {@link #HASTE_STEP} every {@link #HASTE_EVERY},
 * up to {@link #HASTE_MAX}.</li>
 * <li><b>Fed by death</b> (only the bosses that take life): each adventurer who falls within {@link #NEAR} blocks gives
 * it back {@code feed} of its health.</li>
 * <li><b>Fury</b> (one effect per boss, tuned one by one, with no sign on screen): below a third of its health it
 * walks {@code furySpeed} faster.</li>
 * </ul>
 * A fight exists from the first blow of an adventurer until the boss dies, leaves the world or mends completely. It
 * lives in memory only: a server restart ends it. Keep RULES in step with the "key" bosses of bosses.json.
 * What the adventurer is told goes above the hotbar, never to the chat.
 */
public final class BossTrial {
    private BossTrial() {}

    /** reach 0 = any distance; walks = the "from above" rule applies; mends = heals when everyone flees. */
    record Rule(double reach, boolean walks, boolean mends, float feed, double furySpeed) {}

    static final Map<String, Rule> RULES = Map.ofEntries(
            Map.entry("mowziesmobs:ferrous_wroughtnaut", new Rule(24, true, true, 0f, 0.25)),
            Map.entry("aquamirae:captain_cornelia", new Rule(24, true, true, 0f, 0)),
            Map.entry("irons_spellbooks:dead_king", new Rule(24, true, true, 0.10f, 0)),
            Map.entry("minecraft:wither", new Rule(32, false, true, 0.10f, 0)),
            Map.entry("asterion:minotaur", new Rule(24, true, true, 0f, 0)),
            Map.entry("comamigos_balance:cavaleiro_sem_juramento", new Rule(24, true, true, 0f, 0)),
            Map.entry("comamigos_balance:sineiro_afogado", new Rule(18, true, true, 0f, 0)),
            Map.entry("comamigos_balance:coroado_do_inverno", new Rule(24, true, true, 0f, 0)),
            Map.entry("comamigos_balance:guarda_da_seara", new Rule(24, true, true, 0f, 0)),
            Map.entry("comamigos_balance:rei_nao_posto", new Rule(24, true, true, 0f, 0)),
            Map.entry("comamigos_balance:o_peso_do_ceu", new Rule(30, true, true, 0f, 0)),
            Map.entry("comamigos_balance:o_que_dormia_na_pedra", new Rule(34, false, true, 0f, 0)),
            Map.entry("comamigos_balance:a_forja_de_coracoes", new Rule(34, true, true, 0f, 0)),
            Map.entry("cataclysm:scylla", new Rule(32, false, true, 0f, 0)),
            Map.entry("minecraft:ender_dragon", new Rule(0, false, false, 0f, 0)));

    static final double HIGH = 8, NEAR = 48;
    static final int FLEE_TICKS = 400;          // 20 s with nobody near before it starts to mend
    static final float MEND = 0.02f;            // of max health per second
    static final int HASTE_AFTER = 6000;        // 5 min
    static final int HASTE_EVERY = 600;         // 30 s
    static final float HASTE_STEP = 0.10f, HASTE_MAX = 1.0f;
    private static final ResourceLocation FURY = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "boss_fury");

    private static final class Fight {
        final LivingEntity boss;
        final Rule rule;
        final int start;
        int lastNear;

        Fight(LivingEntity boss, Rule rule, int now) {
            this.boss = boss;
            this.rule = rule;
            this.start = now;
            this.lastNear = now;
        }
    }

    private static final Map<UUID, Fight> FIGHTS = new HashMap<>();

    public static void register(IEventBus bus) {
        bus.addListener(LivingIncomingDamageEvent.class, BossTrial::onDamage);
        bus.addListener(LivingDeathEvent.class, BossTrial::onDeath);
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (e.getServer().getTickCount() % 20 == 11 && !FIGHTS.isEmpty()) tick(e.getServer());
        });
    }

    static Rule rule(Entity e) {
        return e instanceof LivingEntity ? RULES.get(EntityType.getKey(e.getType()).toString()) : null;
    }

    /** How much stronger the boss's blows are by now: 0 until HASTE_AFTER, then HASTE_STEP per HASTE_EVERY. */
    static float haste(int elapsedTicks) {
        if (elapsedTicks < HASTE_AFTER) return 0f;
        return Math.min(HASTE_MAX, ((elapsedTicks - HASTE_AFTER) / HASTE_EVERY + 1) * HASTE_STEP);
    }

    private static void onDamage(LivingIncomingDamageEvent e) {
        LivingEntity victim = e.getEntity();
        if (victim.level().isClientSide) return;
        Entity by = e.getSource().getEntity();
        Rule r = rule(victim);
        if (r != null) {
            if (!(by instanceof ServerPlayer sp)) return;
            Component name = victim.getDisplayName().copy().withStyle(ChatFormatting.RED);
            if (r.reach > 0 && sp.distanceToSqr(victim) > r.reach * r.reach) {
                e.setCanceled(true);
                sp.displayClientMessage(Component.translatable("comamigos_balance.boss.too_far", name).withStyle(ChatFormatting.GRAY), true);
                return;
            }
            if (r.walks && victim.onGround() && sp.getY() - victim.getY() > HIGH) {
                e.setCanceled(true);
                sp.displayClientMessage(Component.translatable("comamigos_balance.boss.too_high", name).withStyle(ChatFormatting.GRAY), true);
                return;
            }
            int now = sp.server.getTickCount();
            FIGHTS.computeIfAbsent(victim.getUUID(), u -> new Fight(victim, r, now));
            return;
        }
        if (victim instanceof ServerPlayer sp && by != null) {
            Fight f = FIGHTS.get(by.getUUID());
            if (f == null) return;
            float more = haste(sp.server.getTickCount() - f.start);
            if (more > 0) e.setAmount(e.getAmount() * (1 + more));
        }
    }

    private static void onDeath(LivingDeathEvent e) {
        if (FIGHTS.isEmpty()) return;
        if (e.getEntity() instanceof ServerPlayer dead) {
            for (Fight f : FIGHTS.values()) {
                LivingEntity boss = f.boss;
                if (f.rule.feed <= 0 || !boss.isAlive() || boss.level() != dead.level() || boss.distanceToSqr(dead) > NEAR * NEAR) continue;
                boss.heal(boss.getMaxHealth() * f.rule.feed);
                Component line = Component.translatable("comamigos_balance.boss.feeds", boss.getDisplayName().copy().withStyle(ChatFormatting.RED))
                        .withStyle(ChatFormatting.GRAY);
                for (ServerPlayer sp : dead.serverLevel().players()) {
                    if (sp.distanceToSqr(boss) <= NEAR * NEAR) sp.displayClientMessage(line, true);
                }
            }
        } else {
            Fight f = FIGHTS.remove(e.getEntity().getUUID());
            if (f != null) calm(f.boss);
        }
    }

    private static void tick(MinecraftServer server) {
        int now = server.getTickCount();
        for (Iterator<Fight> it = FIGHTS.values().iterator(); it.hasNext();) {
            Fight f = it.next();
            LivingEntity boss = f.boss;
            if (!boss.isAlive() || boss.isRemoved()) {
                it.remove();
                continue;
            }
            boolean near = false;
            for (ServerPlayer sp : server.getPlayerList().getPlayers()) {
                if (sp.isAlive() && !sp.isSpectator() && sp.level() == boss.level() && sp.distanceToSqr(boss) <= NEAR * NEAR) {
                    near = true;
                    break;
                }
            }
            if (near) {
                f.lastNear = now;
            } else if (f.rule.mends && now - f.lastNear >= FLEE_TICKS) {
                boss.heal(boss.getMaxHealth() * MEND);
                if (boss.getHealth() >= boss.getMaxHealth()) {
                    calm(boss);
                    it.remove();
                    continue;
                }
            }
            if (f.rule.furySpeed > 0) {
                AttributeInstance speed = boss.getAttribute(Attributes.MOVEMENT_SPEED);
                if (speed == null) continue;
                boolean fury = boss.getHealth() <= boss.getMaxHealth() / 3f;
                if (fury && !speed.hasModifier(FURY)) {
                    speed.addTransientModifier(new AttributeModifier(FURY, f.rule.furySpeed, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
                } else if (!fury && speed.hasModifier(FURY)) {
                    speed.removeModifier(FURY);
                }
            }
        }
    }

    private static void calm(LivingEntity boss) {
        AttributeInstance speed = boss.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed != null) speed.removeModifier(FURY);
    }
}
