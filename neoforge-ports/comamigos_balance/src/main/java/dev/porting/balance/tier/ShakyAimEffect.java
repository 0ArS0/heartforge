package dev.porting.balance.tier;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;

/**
 * "Mira Trêmula": marked a ranged weapon above the group's tier while it could still shoot, badly. It no longer shoots
 * (TierEvents), so nothing applies this effect; it stays registered because saved worlds and clients know its id.
 */
public class ShakyAimEffect extends MobEffect {
    public ShakyAimEffect() {
        super(MobEffectCategory.HARMFUL, 0x9C7A4A);
    }
}
