package dev.porting.balance.mixin;

import dev.porting.balance.client.LineageGallery;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** After everyone else has posed the body, the lineage preview (/linhagem) moves it with its own animations. */
@Mixin(value = PlayerModel.class, priority = 2000)
public abstract class LineagePoseMixin {
    @Inject(method = "setupAnim(Lnet/minecraft/world/entity/LivingEntity;FFFFF)V", at = @At("TAIL"), require = 0)
    private void hf$lineagePose(LivingEntity entity, float limbSwing, float limbSwingAmount, float age, float headYaw, float headPitch, CallbackInfo ci) {
        LineageGallery.pose((PlayerModel<?>) (Object) this, entity);
    }
}
