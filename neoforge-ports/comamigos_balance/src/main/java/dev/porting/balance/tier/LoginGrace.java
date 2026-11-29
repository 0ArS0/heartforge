package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * "Chegada": the world (Voxy, chunks, mobs) takes a while to appear after joining, and players were dying before they
 * could see anything. From login until the player first moves or tries to act (no time limit) nothing can hurt the player and mobs drop them as a target, but the
 * player is just as helpless: no attacking, using, placing, breaking, casting or healing with items.
 * Anti-abuse: moving more than MOVE_RADIUS blocks from the login spot ends it at once (it is for standing still while
 * the world loads, not for walking away from a fight), and a player who already had a grace less than COOLDOWN ago
 * (relog spam) gets none.
 */
public final class LoginGrace {
    private LoginGrace() {}

    static final long COOLDOWN = 20L * 60 * 3;   // 3 min between graces for the same player
    static final double MOVE_RADIUS = 0.6;       // the first real step ends it (no time limit: slow PCs may load for minutes)

    static final int SETTLE = 100;               // first 5 s: being placed, remounted, pushed or dropped doesn't count as moving

    private static final class State {
        Vec3 spot;
        Entity vehicle;
        int age;

        State(Vec3 spot, Entity vehicle) {
            this.spot = spot;
            this.vehicle = vehicle;
        }
    }

    private static final Map<UUID, State> ACTIVE = new HashMap<>();
    private static final Map<UUID, Long> LAST = new HashMap<>();

    public static boolean active(Entity e) {
        return e instanceof ServerPlayer sp && ACTIVE.containsKey(sp.getUUID());
    }

    private static long now(ServerPlayer sp) {
        return sp.server.overworld().getGameTime();
    }

    private static void start(ServerPlayer sp) {
        long t = now(sp);
        Long last = LAST.get(sp.getUUID());
        if (last != null && t - last < COOLDOWN) {
            linger(sp, Component.literal("O mundo já te conhece: desta vez ele não espera por você.")
                    .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
            return;
        }
        LAST.put(sp.getUUID(), t);
        ACTIVE.put(sp.getUUID(), new State(sp.position(), sp.getVehicle()));
    }

    private static void end(ServerPlayer sp, boolean moved) {
        if (ACTIVE.remove(sp.getUUID()) == null) return;
        linger(sp, Component.literal(moved ? "Você deu o primeiro passo: o mundo se firmou e já pode te alcançar."
                : "O mundo se firmou ao seu redor. Você está por sua conta.").withStyle(ChatFormatting.GOLD, ChatFormatting.ITALIC));
    }

    /** Lines shown above the hotbar (never in the chat, owner's request 2026-11-17) and kept there for about five seconds. */
    private static final class Line {
        final Component text;
        int left = 100;

        Line(Component text) {
            this.text = text;
        }
    }

    private static final Map<UUID, Line> LINGER = new HashMap<>();

    private static void linger(ServerPlayer sp, Component c) {
        LINGER.put(sp.getUUID(), new Line(c));
        sp.displayClientMessage(c, true);
    }

    private static void refuse(Player p) {
        if (p instanceof ServerPlayer sp && ACTIVE.containsKey(sp.getUUID())) {
            end(sp, true);       // acting means you are ready: the protection ends now
            return;
        }
        if (p instanceof ServerPlayer sp)
            Msg.chat(sp, "comamigos_balance.grace.refuse", Component.literal("Suas mãos ainda não pertencem a este mundo. Espere um instante.")
                    .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC), 40);
    }

    public static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedInEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) start(sp);
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            ACTIVE.remove(e.getEntity().getUUID());
            LINGER.remove(e.getEntity().getUUID());
        });
        bus.addListener(PlayerTickEvent.Post.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp)) return;
            Line line = LINGER.get(sp.getUUID());
            if (line != null) {
                line.left--;
                if (line.left <= 0) LINGER.remove(sp.getUUID());
                else if (line.left == 60) sp.displayClientMessage(line.text, true);   // shown again before it fades
            }
            State s = ACTIVE.get(sp.getUUID());
            if (s == null) return;
            long t = now(sp);
            s.age++;
            // untouchable in every way: no fire, no drowning, no fall waiting for the moment the grace ends
            sp.clearFire();
            sp.setAirSupply(sp.getMaxAirSupply());
            sp.fallDistance = 0;
            sp.setTicksFrozen(0);
            Entity ride = sp.getVehicle();
            if (ride != null) ride.fallDistance = 0;
            if (ride != s.vehicle || s.age <= SETTLE) {
                // (re)mounted, dismounted or still being settled into the world: that is not the player moving
                s.vehicle = ride;
                s.spot = sp.position();
            } else if (ride != null) {
                // riding: the mount may wander, slide or be pushed; only the rider's own hand on the reins counts
                s.spot = sp.position();
                if (sp.xxa != 0 || sp.zza != 0 || sp.isShiftKeyDown()) {
                    end(sp, true);
                    return;
                }
            } else {
                // on foot: a real step sideways (falling or sinking is not a step)
                double dx = sp.getX() - s.spot.x, dz = sp.getZ() - s.spot.z;
                if (dx * dx + dz * dz > MOVE_RADIUS * MOVE_RADIUS) {
                    end(sp, true);
                    return;
                }
            }
            if (t % 20 == 0) {
                sp.displayClientMessage(Component.literal("O mundo se forma ao seu redor... mova-se quando estiver pronto.").withStyle(ChatFormatting.AQUA), true);
                // mobs that already locked on drop the player
                for (Mob m : sp.serverLevel().getEntitiesOfClass(Mob.class, sp.getBoundingBox().inflate(48)))
                    if (m.getTarget() == sp) m.setTarget(null);
            }
        });
        // nothing hurts them, and they hurt nothing
        bus.addListener(EventPriority.HIGHEST, LivingIncomingDamageEvent.class, e -> {
            if (active(e.getEntity()) || active(e.getSource().getEntity())) e.setCanceled(true);
        });
        // backstops for anything that slips past the first gate: no damage lands, and death itself is refused
        bus.addListener(EventPriority.LOWEST, net.neoforged.neoforge.event.entity.living.LivingDamageEvent.Pre.class, e -> {
            if (active(e.getEntity())) e.setNewDamage(0);
        });
        bus.addListener(EventPriority.HIGHEST, net.neoforged.neoforge.event.entity.living.LivingDeathEvent.class, e -> {
            if (active(e.getEntity()) && e.getEntity() instanceof ServerPlayer sp) {
                e.setCanceled(true);
                sp.setHealth(Math.max(1f, sp.getMaxHealth() * 0.5f));
            }
        });
        // the mount under a protected rider is protected too (it was dying, or bolting, with the rider helpless on top)
        bus.addListener(EventPriority.HIGHEST, LivingIncomingDamageEvent.class, e -> {
            if (active(e.getEntity().getControllingPassenger()) || e.getEntity().getPassengers().stream().anyMatch(LoginGrace::active)) e.setCanceled(true);
        });
        bus.addListener(EventPriority.HIGHEST, LivingChangeTargetEvent.class, e -> {
            if (active(e.getNewAboutToBeSetTarget())) e.setCanceled(true);
        });
        // helpless: no attacking, using, placing, breaking
        bus.addListener(EventPriority.HIGHEST, AttackEntityEvent.class, e -> {
            if (active(e.getEntity())) { e.setCanceled(true); refuse(e.getEntity()); }
        });
        bus.addListener(EventPriority.HIGHEST, PlayerInteractEvent.RightClickItem.class, e -> {
            if (active(e.getEntity())) { e.setCanceled(true); refuse(e.getEntity()); }
        });
        bus.addListener(EventPriority.HIGHEST, PlayerInteractEvent.RightClickBlock.class, e -> {
            if (active(e.getEntity())) { e.setCanceled(true); refuse(e.getEntity()); }
        });
        bus.addListener(EventPriority.HIGHEST, PlayerInteractEvent.EntityInteract.class, e -> {
            if (active(e.getEntity())) { e.setCanceled(true); refuse(e.getEntity()); }
        });
        bus.addListener(EventPriority.HIGHEST, PlayerInteractEvent.EntityInteractSpecific.class, e -> {
            if (active(e.getEntity())) { e.setCanceled(true); refuse(e.getEntity()); }
        });
        bus.addListener(EventPriority.HIGHEST, PlayerInteractEvent.LeftClickBlock.class, e -> {
            if (active(e.getEntity())) { e.setCanceled(true); refuse(e.getEntity()); }
        });
        bus.addListener(EventPriority.HIGHEST, BlockEvent.BreakEvent.class, e -> {
            if (active(e.getPlayer())) { e.setCanceled(true); refuse(e.getPlayer()); }
        });
        bus.addListener(EventPriority.HIGHEST, BlockEvent.EntityPlaceEvent.class, e -> {
            if (active(e.getEntity())) e.setCanceled(true);
        });
    }
}
