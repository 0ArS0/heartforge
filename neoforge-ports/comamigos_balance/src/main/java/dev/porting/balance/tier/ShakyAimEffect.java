package dev.porting.balance.tier;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;

/**
 * "Mira Trêmula": holding a bow/crossbow/trident above the group's tier. The penalties themselves (less damage,
 * slower draw, weaker and inaccurate shots, arrows that break) are applied in TierEvents; this is the visible marker.
 */
public class ShakyAimEffect extends MobEffect {
    public ShakyAimEffect() {
        super(MobEffectCategory.HARMFUL, 0x9C7A4A);
    }
}
