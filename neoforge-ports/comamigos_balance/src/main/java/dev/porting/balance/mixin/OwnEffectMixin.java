package dev.porting.balance.mixin;

import dev.porting.balance.tier.EndlessWard;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/** What a player is given is theirs alone: one object handed to everybody is counted down, and stretched, by all of them at once (see {@link EndlessWard}). */
@Mixin(LivingEntity.class)
public abstract class OwnEffectMixin {
    @ModifyVariable(method = "addEffect(Lnet/minecraft/world/effect/MobEffectInstance;Lnet/minecraft/world/entity/Entity;)Z", at = @At("HEAD"), argsOnly = true, ordinal = 0, require = 0)
    private MobEffectInstance comamigos$own(MobEffectInstance given) {
        return EndlessWard.own((LivingEntity) (Object) this, given);
    }
}
