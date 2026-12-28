package dev.porting.balance.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** The other clock that throws out a frozen client: no byte for 30 s. It can't tell how old the connection is, so SlowEntryKeepAliveMixin decides. */
@Mixin(targets = "net.minecraft.server.network.ServerConnectionListener$1")
public abstract class SlowEntryReadTimeoutMixin {
    @ModifyArg(method = "initChannel", at = @At(value = "INVOKE", target = "Lio/netty/handler/timeout/ReadTimeoutHandler;<init>(I)V", remap = false))
    private int hf$waitForSlowEntry(int seconds) {
        return Math.max(seconds, 95);
    }
}
