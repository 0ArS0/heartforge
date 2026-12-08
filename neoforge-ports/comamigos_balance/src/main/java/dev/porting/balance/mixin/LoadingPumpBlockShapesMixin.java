package dev.porting.balance.mixin;

import net.minecraft.world.level.block.state.BlockBehaviour;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Client list, but the class is common code: the pump itself checks it is the render thread with a loading screen up,
 * so on the server or in game this is one cheap check per block state cache rebuild.
 */
@Mixin(BlockBehaviour.BlockStateBase.class)
public abstract class LoadingPumpBlockShapesMixin {
    @Inject(method = "initCache", at = @At("HEAD"), require = 0)
    private void hf$pump(CallbackInfo ci) {
        dev.porting.balance.client.LoadingPump.tick();
    }
}
