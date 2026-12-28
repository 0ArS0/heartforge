package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

/**
 * Dracônico no Ápice, "Erupção Instintiva": a hit that leaves the dragon alive at 4 hearts or less makes the Núcleo de
 * Brasa burst: a fire explosion round the dragon (3 blocks: 2 damage, strong knockback on every creature), then the
 * ground stays molten for 5 s (thin glowing magma + flames, display entities only, nothing really burns): whoever
 * stands in it is slowed and burns as in lava. Paid with 30 gland fuel; 120 s cooldown. Texts in draconic_eruption.json.
 */
public final class DraconicEruption {
    private DraconicEruption() {}

    static final ResourceLocation POWER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "draconic_eruption");
    static final float HEALTH = 8f, DAMAGE = 2f, LAVA = 4f;
    static final double RADIUS = 3.0, KNOCKBACK = 2.0;
    static final int COST = 30, COOLDOWN = 2400, ZONE = 100;
    private static final Map<UUID, Long> READY = new HashMap<>();

    public static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> READY.remove(e.getEntity().getUUID()));
        // dying resets the core: the Erupção is ready again after respawning
        bus.addListener(net.neoforged.neoforge.event.entity.living.LivingDeathEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) READY.remove(sp.getUUID());
        });
        bus.addListener(LivingDamageEvent.Post.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp) || e.getNewDamage() <= 0) return;
            if (!sp.isAlive() || sp.getHealth() <= 0 || sp.getHealth() > HEALTH) return;   // dead or still healthy: nothing
            if (!OriginsCompat.hasPower(sp, POWER) || WingLoad.raceTier(sp) < 3) return;
            ServerLevel l = sp.serverLevel();
            long t = l.getGameTime();
            if (t < READY.getOrDefault(sp.getUUID(), 0L)) return;
            if (!DragonBreath.spendFuel(sp, COST)) return;
            READY.put(sp.getUUID(), t + COOLDOWN);
            erupt(sp, l);
            DragonTrials.erupted(sp);
        });
    }

    private static boolean target(ServerPlayer sp, LivingEntity m) {
        return m != sp && m.isAlive() && !m.isSpectator() && !(m instanceof Player p && (p.isCreative() || !sp.canHarmPlayer(p)));
    }

    private static void erupt(ServerPlayer sp, ServerLevel l) {
        final double ox = sp.getX(), oy = sp.getY(), oz = sp.getZ();
        RandomSource rnd = sp.getRandom();
        // ---- the blast
        for (LivingEntity m : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(RADIUS, 2, RADIUS),
                m -> target(sp, m) && m.distanceToSqr(ox, m.getY(), oz) <= RADIUS * RADIUS)) {
            m.hurt(sp.damageSources().playerAttack(sp), DAMAGE);
            double dx = m.getX() - ox, dz = m.getZ() - oz;
            double d = Math.max(0.3, Math.sqrt(dx * dx + dz * dz));
            m.knockback(KNOCKBACK, -dx / d, -dz / d);
            m.setDeltaMovement(m.getDeltaMovement().add(0, 0.35, 0));
            m.hurtMarked = true;
            m.igniteForSeconds(3);
        }
        l.sendParticles(ParticleTypes.EXPLOSION_EMITTER, ox, oy + 0.8, oz, 1, 0, 0, 0, 0);
        for (int i = 0; i < 72; i++) {                                    // a ring of fire racing outwards
            double a = Math.PI * 2 * i / 72;
            l.sendParticles(ParticleTypes.FLAME, ox, oy + 0.3, oz, 0, Math.cos(a), 0.05, Math.sin(a), 0.35);
            l.sendParticles(ParticleTypes.LARGE_SMOKE, ox, oy + 0.6, oz, 0, Math.cos(a), 0.12, Math.sin(a), 0.2);
        }
        l.sendParticles(ParticleTypes.LAVA, ox, oy + 1, oz, 40, 1.2, 0.5, 1.2, 0);
        l.sendParticles(ParticleTypes.FLAME, ox, oy + 1, oz, 120, 0.6, 1.2, 0.6, 0.25);
        l.playSound(null, ox, oy, oz, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 1.4f, 0.75f);
        l.playSound(null, ox, oy, oz, SoundEvents.BLAZE_SHOOT, SoundSource.PLAYERS, 1.4f, 0.5f);
        l.playSound(null, ox, oy, oz, SoundEvents.ENDER_DRAGON_GROWL, SoundSource.PLAYERS, 0.6f, 1.4f);
        // ---- molten ground (looks only) that spreads from the dragon in a few ticks
        int r = (int) Math.ceil(RADIUS);
        for (int dx = -r; dx <= r; dx++) {
            for (int dz = -r; dz <= r; dz++) {
                double d = Math.sqrt(dx * dx + dz * dz);
                if (d > RADIUS + 0.2) continue;
                double x = Math.floor(ox) + dx + 0.5, z = Math.floor(oz) + dz + 0.5;
                double y = RootFx.ground(l, x, oy, z);
                if (Double.isNaN(y)) continue;
                int delay = (int) Math.round(d * 1.5);
                int hold = ZONE - delay;
                RootFx.later(l, delay, () -> {
                    RootFx.grow(l, x, y + 0.005, z, 90f * rnd.nextInt(4), "minecraft:magma_block", false,
                            1.0f, 0.0625f, 1.0f, 3, hold, true);                   // one pixel of molten rock
                    if (rnd.nextFloat() < 0.65f)
                        RootFx.grow(l, x, y + 0.07, z, 0, "minecraft:fire", false, 0.9f, 0.6f + rnd.nextFloat() * 0.5f, 0.9f,
                                4, hold - 8, true);
                });
            }
        }
        // ---- the zone: slows and burns like lava whoever stands in it
        AABB area = new AABB(ox - RADIUS, oy - 1.5, oz - RADIUS, ox + RADIUS, oy + 2.5, oz + RADIUS);
        for (int tk = 5; tk <= ZONE; tk += 5) {
            final boolean hit = tk % 10 == 0;
            RootFx.later(l, tk, () -> {
                if (rnd.nextFloat() < 0.6f)
                    l.sendParticles(ParticleTypes.LAVA, ox + (rnd.nextDouble() - 0.5) * 5, oy + 0.1, oz + (rnd.nextDouble() - 0.5) * 5, 1, 0, 0, 0, 0);
                l.sendParticles(ParticleTypes.SMALL_FLAME, ox, oy + 0.2, oz, 6, RADIUS * 0.5, 0.1, RADIUS * 0.5, 0.01);
                for (LivingEntity m : l.getEntitiesOfClass(LivingEntity.class, area,
                        m -> target(sp, m) && m.distanceToSqr(ox, m.getY(), oz) <= RADIUS * RADIUS)) {
                    m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 30, 0, false, true, true));
                    if (hit) {
                        m.hurt(l.damageSources().lava(), LAVA);
                        m.igniteForSeconds(8);
                    }
                }
            });
        }
        sp.displayClientMessage(Component.literal("Erupção Instintiva: o Núcleo de Brasa explode e o chão vira lava!")
                .withStyle(ChatFormatting.GOLD), true);
    }
}
