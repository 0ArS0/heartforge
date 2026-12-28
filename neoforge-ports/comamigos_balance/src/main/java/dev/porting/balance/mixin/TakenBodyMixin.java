package dev.porting.balance.mixin;

import dev.porting.balance.tier.TakenGifts;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Coração Caído: what some taken hearts change in the body (Yeti: hunger in the heat; Égide: a shield no axe lowers). */
@Mixin(Player.class)
public abstract class TakenBodyMixin {
    @ModifyVariable(method = "causeFoodExhaustion", at = @At("HEAD"), argsOnly = true)
    private float hf$takenHunger(float spent) {
        return spent * TakenGifts.hunger((Player) (Object) this);
    }

    @Inject(method = "disableShield", at = @At("HEAD"), cancellable = true)
    private void hf$takenShield(CallbackInfo ci) {
        if (TakenGifts.firmShield((Player) (Object) this)) ci.cancel();
    }
}
