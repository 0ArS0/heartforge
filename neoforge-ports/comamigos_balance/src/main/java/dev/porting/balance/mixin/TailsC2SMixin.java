package dev.porting.balance.mixin;

import dev.porting.balance.tier.TailsRace;
import net.enderturret.tailslegacy.neoforge.common.network.C2SPlayerDataMessage;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** A player's own Tails upload is merged with their race's parts (race parts always win) before being broadcast. */
@Mixin(value = C2SPlayerDataMessage.class, remap = false)
public abstract class TailsC2SMixin {
    @Inject(method = "handle", at = @At("HEAD"), cancellable = true, require = 0)
    private static void hf$race(C2SPlayerDataMessage msg, IPayloadContext ctx, CallbackInfo ci) {
        if (msg.partsData() == null || !(ctx.player() instanceof ServerPlayer sp)) return;
        ci.cancel();
        ctx.enqueueWork(() -> TailsRace.apply(sp, msg.partsData()));
    }
}
