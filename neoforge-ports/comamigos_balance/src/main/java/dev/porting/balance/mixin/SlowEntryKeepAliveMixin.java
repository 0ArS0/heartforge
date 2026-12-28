package dev.porting.balance.mixin;

import net.minecraft.Util;
import net.minecraft.server.network.ServerCommonPacketListenerImpl;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/**
 * Entering the world freezes a slow computer for longer than the 30 s the game waits for an answer, and it was thrown out
 * ("Timed out") just before the world showed up. In the first three minutes of a connection the wait is 90 s; after them it is
 * the game's own, so whoever loses the connection in a fight doesn't stay there as a target.
 */
@Mixin(ServerCommonPacketListenerImpl.class)
public abstract class SlowEntryKeepAliveMixin {
    @Shadow private boolean keepAlivePending;
    @Unique private final long hf$since = Util.getMillis();

    @ModifyConstant(method = "keepConnectionAlive", constant = @Constant(longValue = 15000L))
    private long hf$waitForSlowEntry(long normal) {
        return keepAlivePending && Util.getMillis() - hf$since < 180_000L ? 90_000L : normal;
    }
}
