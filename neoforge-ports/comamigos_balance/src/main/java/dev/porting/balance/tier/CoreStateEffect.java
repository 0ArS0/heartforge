package dev.porting.balance.tier;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;

/** Automaton core indicator ("Paredes Abertas" / "Núcleo Sobrecarregado"): no effect of its own, just icon + timer. */
public class CoreStateEffect extends MobEffect {
    public CoreStateEffect(MobEffectCategory category, int color) {
        super(category, color);
    }
}
