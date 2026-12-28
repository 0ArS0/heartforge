package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Demônio: "Brasa Apagada" (comamigos_balance:fiend_doused_ember, every tier). Replaces Origins Fantasy's
 * origins_fantasy:water_damage (2 damage/s in water and rain), which the pack no longer grants the fiend:
 *  - water never hurts him, but douses his ember: in water (or after STORM_EXPOSURE_TICKS under a thunderstorm) he gets
 *    Fraqueza I, Cansaço I, Escuridão and Lentidão I, refreshed every second for DEBUFF_TICKS, so they linger 5 s after he dries off;
 *  - normal rain evaporates on his body heat (a little steam, no debuff);
 *  - entering water ends an active Ignição Infernal (InfernalIgnition, the cooldown keeps running).
 * Safety net: drowning damage while he still has air (i.e. not real drowning) is cancelled.
 */
public final class DousedEmber {
    private DousedEmber() {}

    public static final ResourceLocation POWER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fiend_doused_ember");
    static final int REFRESH_TICKS = 20;
    static final int DEBUFF_TICKS = 100;               // lingers 5 s after leaving the water
    static final int STORM_EXPOSURE_TICKS = 100;       // 5 s under a thunderstorm before the rain wins

    private static final Map<UUID, Integer> STORM = new HashMap<>();
    private static final Set<UUID> WET = new HashSet<>();

    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("neoorigins")) return;
        bus.addListener(ServerTickEvent.Post.class, e -> {
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) {
                if (sp.tickCount % REFRESH_TICKS == 0) tick(sp);
            }
        });
        bus.addListener(LivingIncomingDamageEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && e.getSource().is(DamageTypes.DROWN) && sp.getAirSupply() > 0
                    && sp.isInWaterRainOrBubble() && OriginsCompat.hasPower(sp, POWER)) e.setCanceled(true);
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            STORM.remove(e.getEntity().getUUID());
            WET.remove(e.getEntity().getUUID());
        });
    }

    static boolean doused(ServerPlayer sp) {
        return WET.contains(sp.getUUID());
    }

    private static void tick(ServerPlayer sp) {
        if (!sp.isAlive() || sp.isSpectator() || !OriginsCompat.hasPower(sp, POWER)) {
            STORM.remove(sp.getUUID());
            WET.remove(sp.getUUID());
            return;
        }
        ServerLevel l = sp.serverLevel();
        boolean rain = l.isRainingAt(sp.blockPosition()) || l.isRainingAt(sp.blockPosition().above());   // Entity#isInRain is private in 1.21.1
        int storm = l.isThundering() && rain && !Lair.sheltered(sp) ? STORM.merge(sp.getUUID(), REFRESH_TICKS, Integer::sum) : 0;
        if (storm == 0) STORM.remove(sp.getUUID());
        boolean wet = sp.isInWaterOrBubble() || storm >= STORM_EXPOSURE_TICKS;
        if (!wet) {
            WET.remove(sp.getUUID());
            if (rain) l.sendParticles(ParticleTypes.CLOUD, sp.getX(), sp.getY() + 1.6, sp.getZ(), 2, 0.3, 0.2, 0.3, 0.01);
            return;
        }
        sp.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, DEBUFF_TICKS, 0, false, true, true));
        sp.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, DEBUFF_TICKS, 0, false, true, true));
        sp.addEffect(new MobEffectInstance(MobEffects.DARKNESS, DEBUFF_TICKS, 0, false, true, true));
        sp.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, DEBUFF_TICKS, 0, false, true, true));
        l.sendParticles(ParticleTypes.CLOUD, sp.getX(), sp.getY() + 1.0, sp.getZ(), 6, 0.4, 0.5, 0.4, 0.02);
        if (sp.getRandom().nextInt(3) == 0) {
            l.playSound(null, sp.getX(), sp.getY(), sp.getZ(), SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 0.5f, 1.2f + sp.getRandom().nextFloat() * 0.4f);
        }
        if (WET.add(sp.getUUID())) {
            if (!sp.isInWaterOrBubble()) LineageTrials.doused(sp);
            sp.displayClientMessage(Component.translatable("comamigos_balance.doused_ember.enter").withStyle(ChatFormatting.AQUA), true);
        }
        InfernalIgnition.stop(sp, "comamigos_balance.ignition.doused");
    }
}
