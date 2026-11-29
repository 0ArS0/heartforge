package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;

/**
 * "Ar Escaldante": the Nether air is too hot for a group below tier IV. Its level builds up with time spent there
 * (see TierEvents#netherHeat). Every 3 s it deals 1/2/3/4/6 damage of comamigos_balance:nether_heat (bypasses armor);
 * fire resistance blocks it at I-III and does nothing from IV on. Fire-immune races (NeoOrigins) take
 * nothing until level VI, "Derretimento": 1.5 damage every half second that ignores every protection.
 */
public class NetherHeatEffect extends MobEffect {
    public static final ResourceKey<DamageType> DAMAGE = ResourceKey.create(Registries.DAMAGE_TYPE,
            ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "nether_heat"));

    /** Amplifier of level VI (Derretimento). */
    public static final int MELTDOWN = 5;
    /** Damage every 3 s for levels I..V. */
    private static final float[] DAMAGE_BY_LEVEL = {1f, 2f, 3f, 4f, 6f};

    public NetherHeatEffect() {
        super(MobEffectCategory.HARMFUL, 0xFF6A1A);
    }

    @Override
    public boolean shouldApplyEffectTickThisTick(int duration, int amplifier) {
        return true;
    }

    @Override
    public boolean applyEffectTick(LivingEntity entity, int amplifier) {
        if (entity.level() instanceof ServerLevel level) {
            DamageSource src = new DamageSource(level.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(DAMAGE));
            if (amplifier >= MELTDOWN) {
                // VI - Derretimento: the organs melt. Continuous damage that nothing protects against.
                if (entity.tickCount % 10 == 0) {
                    entity.invulnerableTime = 0;
                    entity.hurt(src, 1.5f);
                }
            } else if (entity.tickCount % 60 == 0) {
                float dmg = DAMAGE_BY_LEVEL[Math.min(4, amplifier)];
                if (FireImmunity.raceImmune(entity)) {
                    dmg = 0; // fire-immune races (dragon blood, blaze...) hold out until the meltdown
                } else if (entity.hasEffect(MobEffects.FIRE_RESISTANCE)) {
                    // fire resistance holds levels I-III; from IV on the heat goes through it
                    if (amplifier <= 2) dmg = 0;
                }
                if (dmg > 0) entity.hurt(src, dmg);
            }
            if (entity.tickCount % 10 == 0) {
                level.sendParticles(ParticleTypes.SMALL_FLAME, entity.getX(), entity.getY() + 1.0, entity.getZ(),
                        3, 0.3, 0.5, 0.3, 0.01);
            }
        }
        return true;
    }
}
