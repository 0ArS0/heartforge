package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import dev.porting.balance.client.LineageGallery;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/** On the lineage screen, with the button that hides one's things: backpack and trinkets are left out of the body too. */
@Mixin(LivingEntityRenderer.class)
public abstract class LineageBareMixin {
    @WrapWithCondition(method = "render(Lnet/minecraft/world/entity/LivingEntity;FFLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;I)V",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/entity/layers/RenderLayer;render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;ILnet/minecraft/world/entity/Entity;FFFFFF)V"), require = 0)
    private boolean hf$worn(RenderLayer<?, ?> layer, PoseStack pose, MultiBufferSource buffers, int light, Entity entity, float swing, float amount, float partial, float age, float yaw, float pitch) {
        return !LineageGallery.leavesOut(layer);
    }
}
