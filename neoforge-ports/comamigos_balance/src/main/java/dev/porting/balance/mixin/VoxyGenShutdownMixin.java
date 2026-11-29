package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;

/**
 * Leaving a world played alone: the far-terrain generator hands back its chunk tickets while the chunk system is still
 * busy on another thread, which now and then threw "Async update chunks" and took the whole game down on the way out.
 * The world is closing anyway and drops every ticket by itself, so a failure here is let go.
 */
@Pseudo
@Mixin(targets = "com.ethan.voxyworldgenv2.core.ChunkGenerationManager", remap = false)
public abstract class VoxyGenShutdownMixin {
    @WrapMethod(method = "releaseAllTickets", require = 0)
    private void hf$quietRelease(Operation<Void> original) {
        try {
            original.call();
        } catch (RuntimeException e) {
            org.slf4j.LoggerFactory.getLogger("Heartforge").warn("far-terrain tickets not released cleanly on shutdown: {}", e.toString());
        }
    }
}
