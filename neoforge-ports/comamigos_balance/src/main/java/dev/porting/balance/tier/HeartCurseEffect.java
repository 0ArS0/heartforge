package dev.porting.balance.tier;

import java.util.Set;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.common.EffectCure;

/**
 * A "Maldição" left by eating a Tier Heart. Permanent: no cure works on it (milk, totems...), only the
 * Elixir Purificador removes it (see Curses). Attribute penalties are added at registration; the per-tick ones live here.
 */
public class HeartCurseEffect extends MobEffect {
    public enum Kind { INDIGESTION, BRASS_HEART, MAGMA_FEVER, WITHERING_BLOOD, DRAGON_WEIGHT, DROWNED_LUNGS, VOID_WITHIN }

    private final Kind kind;

    public HeartCurseEffect(Kind kind, int color) {
        super(MobEffectCategory.HARMFUL, color);
        this.kind = kind;
    }

    public Kind kind() {
        return kind;
    }

    @Override
    public void fillEffectCures(Set<EffectCure> cures, MobEffectInstance instance) {
        // nothing cures it: not milk, not totems, not honey...
    }

    @Override
    public boolean shouldApplyEffectTickThisTick(int duration, int amplifier) {
        return true;
    }

    @Override
    public boolean applyEffectTick(LivingEntity entity, int amplifier) {
        if (entity.level().isClientSide) return true;
        switch (kind) {
            // like Hunger I, forever
            case INDIGESTION -> {
                if (entity instanceof Player p) p.causeFoodExhaustion(0.005f);
            }
            // air runs out twice as fast underwater
            case DROWNED_LUNGS -> {
                if (entity.isEyeInFluid(net.minecraft.tags.FluidTags.WATER) && entity.tickCount % 2 == 0
                        && !entity.hasEffect(MobEffects.WATER_BREATHING) && !entity.hasEffect(MobEffects.CONDUIT_POWER)) {
                    entity.setAirSupply(Math.max(-19, entity.getAirSupply() - 1));
                }
            }
            // the void pulses inside: a few seconds of Darkness every minute
            case VOID_WITHIN -> {
                if (entity.tickCount % 1200 == 0) {
                    entity.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 80, 0, false, false, false));
                }
            }
            default -> { }
        }
        return true;
    }
}
