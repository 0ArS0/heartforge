package dev.porting.balance.mixin;

import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.GoalSelector;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Mob#targetSelector is protected: lets Profano (HolyWeakness) give Iron's Spells priests a "hunt fiends" goal. */
@Mixin(Mob.class)
public interface MobTargetSelectorAccessor {
    @Accessor("targetSelector")
    GoalSelector comamigos$targetSelector();
}
