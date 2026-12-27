package dev.porting.balance.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.porting.balance.client.DragonWings;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** One pair of wings at a time: neither the Dracônico, whose wings are ours (client.DragonWings), nor a previewed lineage wears this model as well. */
@Mixin(targets = "fuzs.fantasticwings.client.renderer.entity.layers.LayerWings", remap = false)
public abstract class LayerWingsMixin {
    @Inject(method = "render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;ILnet/minecraft/client/player/AbstractClientPlayer;FFFFFF)V",
            at = @At("HEAD"), cancellable = true, require = 0)
    private void hf$ownWings(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer p, float a, float b, float c, float d, float e, float f, CallbackInfo ci) {
        if (DragonWings.on(p)) ci.cancel();
    }
}
