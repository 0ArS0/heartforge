package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;

/**
 * A creature that keeps killing the same person where they come back to life leaves nobody able to play. The second
 * time the same creature kills the same player within a few minutes it is sated and vanishes (no drops, no reward).
 * The key bosses of the progression and the guardians of the dead places are never removed this way: those fights are
 * meant to be lost and retried, and a guardian already goes back home on his own when nobody is left near.
 */
public final class SpawnCamp {
    private SpawnCamp() {}

    static final long WINDOW = 20L * 60 * 4;   // 4 min between the kills
    static final int KILLS = 2;

    private record Last(UUID mob, int count, long at) {}

    private static final Map<UUID, Last> LAST = new HashMap<>();

    public static void register(IEventBus bus) {
        bus.addListener(EventPriority.LOWEST, LivingDeathEvent.class, e -> {
            if (e.isCanceled() || !(e.getEntity() instanceof ServerPlayer sp)) return;
            if (!(e.getSource().getEntity() instanceof Mob mob) || !mob.isAlive()) return;
            if (mob instanceof dev.porting.balance.guardian.Guardian) return;
            if (BossProximity.KEY_BOSSES.contains(EntityType.getKey(mob.getType()).toString())) return;
            long now = sp.server.overworld().getGameTime();
            Last l = LAST.get(sp.getUUID());
            int count = l != null && l.mob().equals(mob.getUUID()) && now - l.at() < WINDOW ? l.count() + 1 : 1;
            if (count < KILLS) {
                LAST.put(sp.getUUID(), new Last(mob.getUUID(), count, now));
                return;
            }
            LAST.remove(sp.getUUID());
            if (mob.level() instanceof ServerLevel level) {
                level.sendParticles(ParticleTypes.LARGE_SMOKE, mob.getX(), mob.getY() + mob.getBbHeight() / 2, mob.getZ(), 40,
                        mob.getBbWidth() / 2, mob.getBbHeight() / 2, mob.getBbWidth() / 2, 0.02);
                level.playSound(null, mob.blockPosition(), SoundEvents.SOUL_ESCAPE.value(), SoundSource.HOSTILE, 1.2f, 0.7f);
            }
            sp.sendSystemMessage(Component.empty()
                    .append(mob.getDisplayName().copy().withStyle(ChatFormatting.RED))
                    .append(Component.literal(" já teve o que queria de você. Saciado, some nas sombras e não espera a sua volta.")
                            .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC)));
            mob.discard();
        });
    }
}
