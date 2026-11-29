package dev.porting.balance.mixin;

import dev.porting.balance.client.TailsSelfClient;
import net.enderturret.tailslegacy.neoforge.common.network.S2CPlayerDataMessage;
import net.neoforged.neoforge.network.handling.IPayloadContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Tails ignores server data about the local player; keep it so the player sees their race parts on themself. */
@Mixin(value = S2CPlayerDataMessage.class, remap = false)
public abstract class TailsS2CSelfMixin {
    @Inject(method = "handle", at = @At("HEAD"), require = 0)
    private static void hf$self(S2CPlayerDataMessage msg, IPayloadContext ctx, CallbackInfo ci) {
        ctx.enqueueWork(() -> TailsSelfClient.received(msg.uuid(), msg.partsData()));
    }
}
