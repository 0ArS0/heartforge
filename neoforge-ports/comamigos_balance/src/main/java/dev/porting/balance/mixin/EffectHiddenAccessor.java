package dev.porting.balance.mixin;

import net.minecraft.world.effect.MobEffectInstance;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(MobEffectInstance.class)
public interface EffectHiddenAccessor {
    @Accessor("hiddenEffect")
    MobEffectInstance comamigos$hidden();

    @Accessor("hiddenEffect")
    void comamigos$hidden(MobEffectInstance hidden);
}
