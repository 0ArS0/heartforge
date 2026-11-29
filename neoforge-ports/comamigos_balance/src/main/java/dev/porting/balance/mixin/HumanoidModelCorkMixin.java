package dev.porting.balance.mixin;

import dev.porting.balance.client.ElixirClient;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The free arm reaches for the cork of an elixir being opened; see {@link ElixirClient#reach}. */
@Mixin(HumanoidModel.class)
public abstract class HumanoidModelCorkMixin {
    @Inject(method = "setupAnim(Lnet/minecraft/world/entity/LivingEntity;FFFFF)V", at = @At("TAIL"), require = 0)
    private void hf$reachForCork(LivingEntity entity, float limbSwing, float limbSwingAmount, float age, float headYaw, float headPitch, CallbackInfo ci) {
        if (entity.isUsingItem()) ElixirClient.reach((HumanoidModel<?>) (Object) this, entity);
    }
}
