package dev.porting.balance.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.porting.balance.client.ElfCloakClient;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * WaveyCapes does not let the vanilla cape layer be added at all and draws capes with a layer of its own, so
 * ElfCloakCapeMixin never sees them: an Elf with an account cape (Migrator and the like) would wear it and the moon
 * cloak at once. Where the cloak is drawn, this one is not. Without WaveyCapes, or with a version that renamed the
 * method, this simply does not apply.
 */
@Pseudo
@Mixin(targets = "dev.tr7zw.waveycapes.renderlayers.CustomCapeRenderLayer", remap = false)
public abstract class ElfCloakWaveyMixin {
    @Inject(method = "render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;ILnet/minecraft/client/player/AbstractClientPlayer;FFFFFF)V",
            at = @At("HEAD"), cancellable = true, require = 0)
    private void heartforge$elfCloak(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer p, float limbSwing,
                                     float limbSwingAmount, float partialTick, float ageInTicks, float netHeadYaw, float headPitch,
                                     CallbackInfo ci) {
        if (ElfCloakClient.stage(p) != 0) ci.cancel();
    }
}
