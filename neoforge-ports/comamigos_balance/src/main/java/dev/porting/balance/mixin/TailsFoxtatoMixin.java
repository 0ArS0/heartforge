package dev.porting.balance.mixin;

import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Tails Legacy 4.0.5 crashes client setup when Botania is present (registers a class with no listeners). Skip it. */
@Pseudo
@Mixin(targets = "net.enderturret.tailslegacy.neoforge.client.ClientEventHandler$Mod", remap = false)
public abstract class TailsFoxtatoMixin {
    @Inject(method = "registerFoxtato", at = @At("HEAD"), cancellable = true, require = 0)
    private static void hf$noFoxtato(CallbackInfo ci) {
        ci.cancel();
    }
}
