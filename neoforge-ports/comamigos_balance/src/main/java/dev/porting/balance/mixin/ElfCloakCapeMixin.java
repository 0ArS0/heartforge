package dev.porting.balance.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.porting.balance.client.ElfCloakClient;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.layers.CapeLayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Client: an Elf from the Ascended stage on wears the moon cloak (client.ElfCloakClient) instead of their own cape,
 * so the two are never drawn one through the other.
 */
@Mixin(CapeLayer.class)
public abstract class ElfCloakCapeMixin {
    @Inject(method = "render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;ILnet/minecraft/client/player/AbstractClientPlayer;FFFFFF)V",
            at = @At("HEAD"), cancellable = true)
    private void heartforge$elfCloak(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer p, float limbSwing,
                                     float limbSwingAmount, float partialTick, float ageInTicks, float netHeadYaw, float headPitch,
                                     CallbackInfo ci) {
        if (ElfCloakClient.stage(p) != 0) ci.cancel();
    }
}
