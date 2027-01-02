package dev.porting.balance.tier;

import dev.porting.balance.mixin.EffectHiddenAccessor;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import org.slf4j.LoggerFactory;

/**
 * The Kraken's entrance (Block Factory's Bosses) gives everyone near it five seconds of Resistance 255, hidden, every
 * tick, and always the same static object. The cleric's power (NeoOrigins, mod_potion_duration) doubles the duration of
 * whatever it is given by changing that object: in 25 ticks the five seconds were 2^31, for everybody, and nobody could
 * be hurt again (seen on the server 2027-01-02, four players). So each player gets a copy of their own, and whoever
 * still carries the old one loses it on arriving.
 */
public final class EndlessWard {
    private EndlessWard() {}

    private static final int HOUR = 20 * 3600;

    public static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedInEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp)) return;
            MobEffectInstance cur = sp.getEffect(MobEffects.DAMAGE_RESISTANCE);
            if (cur == null || cur.getAmplifier() < 4 || cur.isInfiniteDuration() || cur.getDuration() < HOUR) return;
            sp.removeEffect(MobEffects.DAMAGE_RESISTANCE);
            LoggerFactory.getLogger("comamigos_balance").info("{} arrived with endless immunity (level {}, {} ticks): removed",
                    sp.getGameProfile().getName(), cur.getAmplifier(), cur.getDuration());
        });
    }

    public static MobEffectInstance own(LivingEntity who, MobEffectInstance given) {
        if (!(who instanceof ServerPlayer) || given == null || given.getClass() != MobEffectInstance.class) return given;
        MobEffectInstance mine = new MobEffectInstance(given);
        ((EffectHiddenAccessor) (Object) mine).comamigos$hidden(((EffectHiddenAccessor) (Object) given).comamigos$hidden());
        return mine;
    }
}
